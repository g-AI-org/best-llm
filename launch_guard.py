"""Antigravity PreToolUse check for new T3 sessions. Never rewrites or approves a call."""

import json
import sys

from route import load_policy

TOOLS = {"t3_thread_launch", "create_threads", "delegate_task"}
SERVERS = {"t3-code", "t3_code", "t3_code_direct"}


def t3_call(event):
    if event.get("hookEventName") != "PreToolUse":
        return None
    call = event["toolCall"]
    name = call["name"]
    args = call["args"]
    if name == "call_mcp_tool":
        if args.get("ServerName") not in SERVERS or args.get("ToolName") not in TOOLS:
            return None
        params = args.get("Arguments", {})
        return args["ToolName"], json.loads(params) if isinstance(params, str) else params
    for tool in TOOLS:
        for server in SERVERS:
            if name in (f"mcp_{server}_{tool}", f"mcp__{server}__{tool}", f"{server}.{tool}"):
                return tool, args
    return None


def selections(tool, args):
    if tool == "t3_thread_launch":
        if args.get("message") or args.get("attachments"):
            selection = args.get("modelSelection") or {}
            yield selection.get("instanceId"), selection.get("model")
    else:
        for item in args["threads"] if tool == "create_threads" else [args]:
            if tool == "create_threads" and not item.get("prompt"):
                continue
            target = item.get("target") or {}
            yield target.get("providerInstanceId"), target.get("model")


def guard(event):
    call = t3_call(event)
    if call is None:
        return {}
    selected = list(selections(*call))
    if not selected:
        return {}
    if any(not all(isinstance(v, str) and v.strip() for v in pair) for pair in selected):
        return {"decision": "deny", "reason": "Choose an explicit provider instance and model for every new T3 session. Check g-ai/best-llm and the live catalog before retrying."}
    policy, profiles = load_policy()
    economy = {name for key, profile in profiles.items()
               if policy["models"][key]["cost_tier"] == "economy" for name in profile["ids"]}
    if any(model not in economy for _, model in selected):
        default = policy["models"][policy["routing"]["default"]]["display_name"]
        return {"decision": "ask",
                "reason": f"A new T3 session uses a premium or unverified model. The ordinary default is {default}. Confirm that this scope and cost are authorized."}
    return {}


if __name__ == "__main__":
    try:
        output = guard(json.load(sys.stdin))
    except (ValueError, OSError, KeyError, TypeError, AttributeError):
        output = {"decision": "ask", "reason": "Could not verify the T3 launch or the local model policy."}
    print(json.dumps(output))

import json
import unittest

from launch_guard import guard


def event(tool="t3_thread_launch", model="gemini-helium"):
    return {"hookEventName": "PreToolUse", "toolCall": {
        "name": "mcp_t3-code_" + tool,
        "args": {"modelSelection": {"instanceId": "provider", "model": model},
                 "message": "Private task"}}}


class GuardTests(unittest.TestCase):
    def test_no_approval_or_overwrite_for_economy(self):
        self.assertEqual(guard(event()), {})

    def test_premium_or_unverified_requires_cost_review(self):
        for model in ("gemini-4-neon", "gpt-6.3-astra", "unknown", "gemini-helium-extra"):
            result = guard(event(model=model))
            self.assertEqual(result["decision"], "ask")
            self.assertNotIn("Private task", str(result))
            self.assertNotIn("overwrite", result)

    def test_no_inheritance(self):
        for missing in ("model", "instanceId"):
            data = event()
            del data["toolCall"]["args"]["modelSelection"][missing]
            self.assertEqual(guard(data)["decision"], "deny")

    def test_lazy_tools(self):
        data = event()
        for params in (data["toolCall"]["args"], json.dumps(data["toolCall"]["args"])):
            data["toolCall"] = {"name": "call_mcp_tool", "args": {
                "ServerName": "t3-code", "ToolName": "t3_thread_launch", "Arguments": params}}
            self.assertEqual(guard(data), {})

    def test_mixed_batch_and_delegation(self):
        data = event("create_threads")
        items = [{"prompt": "work", "target": {"providerInstanceId": "provider", "model": model}}
                 for model in ("gemini-helium", "gemini-4-neon")]
        data["toolCall"]["args"] = {"threads": items}
        self.assertEqual(guard(data)["decision"], "ask")
        data["toolCall"] = {"name": "mcp__t3_code_direct__delegate_task",
                            "args": {"task": "work", "target": items[0]["target"]}}
        self.assertEqual(guard(data), {})
        del data["toolCall"]["args"]["target"]
        self.assertEqual(guard(data)["decision"], "deny")

    def test_idle_thread_and_unrelated_calls_pass_through(self):
        data = event(model="gemini-4-neon")
        del data["toolCall"]["args"]["message"]
        self.assertEqual(guard(data), {})
        self.assertEqual(guard(event("t3_thread_read", "gemini-4-neon")), {})
        data["toolCall"]["name"] = "mcp_other_t3_thread_launch"
        self.assertEqual(guard(data), {})
        data["toolCall"] = {"name": "call_mcp_tool", "args": {
            "ServerName": "other", "ToolName": "t3_thread_launch", "Arguments": "invalid"}}
        self.assertEqual(guard(data), {})

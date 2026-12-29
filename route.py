"""Rank a task or check a proposed model locally. Never contacts a provider."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent


def load_policy(root=ROOT):
    policy = json.loads((root / "policy.json").read_text(encoding="utf-8"))
    profiles = json.loads((root / "profiles.json").read_text(encoding="utf-8"))
    if policy["schema_version"] != "1.0.0" or profiles.keys() != policy["models"].keys():
        raise ValueError("Incompatible model policy or profile set")
    return policy, profiles


def rank(policy, profiles, task):
    """Keep the user's dated order. Availability and approval are separate checks."""
    keys = policy["routing"]["by_task"].get(task)
    if not keys:
        raise ValueError("Unknown task. Choose a task from --list.")
    return [
        {
            "key": key,
            "label": policy["models"][key]["display_name"],
            "tier": policy["models"][key]["cost_tier"],
            "ids": profiles[key]["ids"],
        }
        for key in keys
    ]


def check(ranked, model, eligible, *, evidence="", authorized=False):
    """Validate the proposed exact catalog ID. Never silently change the model."""
    if model not in eligible:
        raise ValueError("Verify the exact model in the eligible live catalog first.")
    matches = [candidate for candidate in ranked if model in candidate["ids"]]
    if len(matches) != 1:
        raise ValueError("Model outside this task's ranking. Check the scope and current policy.")
    candidate = matches[0]
    if candidate["tier"] == "premium" and not authorized:
        raise ValueError("Premium selection requires existing, task-specific user authorization.")
    if (candidate != ranked[0] or candidate["tier"] != "economy") and not evidence.strip():
        raise ValueError("Give concrete task and cost evidence for departing from the economy default.")
    if candidate["tier"] not in ("economy", "premium", "unknown", "standard"):
        raise ValueError("Unrecognized cost tier.")
    return candidate


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", nargs="?")
    parser.add_argument("--list", action="store_true", help="List task keys")
    parser.add_argument("--check", metavar="ID", help="Check an exact model ID before dispatch")
    parser.add_argument("--eligible", nargs="+", default=[], metavar="ID",
                        help="Current catalog IDs after eligibility, cost and capacity checks")
    parser.add_argument("--evidence", default="", help="Short, non-sensitive reason for escalation or alternative")
    parser.add_argument("--authorized", action="store_true",
                        help="User already authorized this specific premium scope or budget")
    args = parser.parse_args(argv)
    try:
        policy, profiles = load_policy()
        if args.list:
            print(" ".join(policy["routing"]["by_task"]))
            return 0
        if not args.task:
            parser.error("Provide a task or --list")
        rows = rank(policy, profiles, args.task)
        result = {"task": args.task, "preferences_as_of": policy["preferences_as_of"]}
        if args.check is None:
            result["ranking_only"] = rows
        else:
            selected = check(rows, args.check, args.eligible, evidence=args.evidence, authorized=args.authorized)
            result.update(checked_model=args.check, cost_tier=selected["tier"])
        print(json.dumps(result))
        return 0
    except (KeyError, OSError, TypeError, ValueError) as exc:
        print(f"Cannot select a model. {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

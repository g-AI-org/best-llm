"""Validate policy.json against policy.schema.json and check model-reference consistency."""

from datetime import date
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, FormatChecker


def validate_policy(root: Path) -> list[str]:
    errors: list[str] = []

    policy_path = root / "policy.json"
    schema_path = root / "policy.schema.json"

    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))

    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    for err in sorted(validator.iter_errors(policy), key=lambda e: list(e.path)):
        location = ".".join(str(part) for part in err.path) or "<root>"
        errors.append(f"Schema error at {location}: {err.message}")

    if errors:
        return errors

    # Verify $schema points to the local policy.schema.json file.
    declared_schema = (root / policy["$schema"]).resolve()
    if declared_schema != schema_path.resolve():
        errors.append(
            f"$schema must resolve to policy.schema.json (got {policy['$schema']!r})"
        )

    # Verify preferences_as_of is a valid ISO 8601 calendar date.
    try:
        date.fromisoformat(policy["preferences_as_of"])
    except ValueError:
        errors.append(
            f"preferences_as_of is not a valid ISO date: {policy['preferences_as_of']!r}"
        )

    models = policy["models"]
    routing = policy["routing"]

    # Display names must be unique (case-insensitive) to avoid ambiguous user labels.
    seen_display_names: dict[str, str] = {}
    for model_key, model_cfg in models.items():
        norm_name = model_cfg["display_name"].strip().lower()
        if norm_name in seen_display_names:
            errors.append(
                f"Duplicate display_name {model_cfg['display_name']!r} "
                f"for models {seen_display_names[norm_name]!r} and {model_key!r}"
            )
        seen_display_names[norm_name] = model_key

    # Default model must exist in models.
    if routing["default"] not in models:
        errors.append(f"Unknown default model: {routing['default']!r}")

    # All candidates must cover the task, including alternatives.
    by_task = routing["by_task"]
    for task, candidates in by_task.items():
        unknown = [m for m in candidates if m not in models]
        if unknown:
            errors.append(f"Unknown model(s) in routing.by_task[{task!r}]: {unknown}")
            continue
        for key in candidates:
            if task not in models[key]["roles"]:
                errors.append(f"Model {key!r} does not cover task {task!r}")

    # Every declared model role must have a routing entry.
    for model_key, model_cfg in models.items():
        for role in model_cfg["roles"]:
            if model_key not in by_task.get(role, []):
                errors.append(
                    f"Model {model_key!r} declares unrouted role {role!r}"
                )

    profiles = json.loads((root / "profiles.json").read_text(encoding="utf-8"))
    if not isinstance(profiles, dict):
        return errors + ["Expected an object of model profiles"]
    if models.keys() != profiles.keys():
        errors.append("Every model needs exactly one context profile")
    seen_ids = set()
    for key, profile in profiles.items():
        if not isinstance(profile, dict):
            errors.append(f"Expected an object for {key}")
            continue
        ids = profile.get("ids")
        for field in ("focus", "coordinator"):
            if field == "coordinator" and field not in profile:
                continue
            hint = profile.get(field)
            if not isinstance(hint, str) or not hint.strip() or len(hint) > 250:
                errors.append(f"Invalid {field} hint for {key}")
        if not isinstance(ids, list) or not ids:
            errors.append(f"Missing ID for {key}")
            continue
        for model_id in ids:
            if (not isinstance(model_id, str) or not model_id.strip()
                    or model_id != model_id.strip().casefold() or model_id in seen_ids):
                errors.append(f"Invalid or ambiguous model ID for {key}")
                continue
            seen_ids.add(model_id)
    if models.get(routing["default"], {}).get("cost_tier") != "economy":
        errors.append("An economy model is required for the default route")
    return errors


def main() -> int:
    root = Path(__file__).resolve().parent
    errors = validate_policy(root)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print("Policy schema and routing references valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

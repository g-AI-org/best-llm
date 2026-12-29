# Best LLM

[The model policy](policy.json) is a dated ranking for this user's work.
[Profiles](profiles.json) map provider IDs to compact context hints. The
rankings describe preferences. They do not establish benchmark scores, live
availability, pricing or account balances.

## Choose a model

Use the current [best-llm](https://github.com/g-AI-org/best-llm) checkout.
For the shared context generator, keep it next to
[swe-rules](https://github.com/g-AI-org/swe-rules) under `g-ai/`.
The selector runs independently of the context generator.

Check whether a newer approved revision exists before routing a new wave.
Keep local policy changes intact. If the remote cannot be checked, report that
limitation and use the last verified local policy without automatic escalation.

1. Reuse the current session where practical. Split out only necessary,
   independent work. Pick a task with `python3 route.py --list`.
2. Run `python3 route.py TASK`. The ordered entries come from
   `routing.by_task`. Select the cheapest capable route using current
   role-specific evidence. Multiple repositories or a coordinator with
   a premium model do not establish difficulty.
3. Resolve exact IDs from the live catalog. Apply the shared
   [budget and privacy checks](https://github.com/g-AI-org/swe-rules/blob/main/docs/models-and-agents.html#selection).
   Supply only eligible IDs. An unlisted or missing model needs a fresh
   decision. The tool never substitutes a different model.
4. Run the check below before dispatch. It checks the proposed ID against
   the supplied evidence. The caller still verifies eligibility, quota and
   authorization. This tool cannot grant permission or launch anything.

```sh
python3 route.py routine_implementation
python3 route.py routine_implementation --check gemini-helium --eligible gemini-helium
```

For an alternative, supply a short, non-sensitive `--evidence` summary.
For a premium choice, also supply `--authorized` only when the user has
already authorized that specific work or budget. Check paid use separately
even for an economy model. Keep the escalation narrow and return routine
follow-up to an economical route. Preserve the user's explicit model
instructions and disclose unavailable options. Never place account details,
prompts or secrets on a command line.

## Worker launches

The optional [Antigravity hook](launch_guard.py) checks new T3 thread,
batch and delegation calls. A workspace can install it for
[`PreToolUse`](https://antigravity.google/docs/hooks/?tab=cli).
It rejects missing model or provider choices and returns a request for
review for premium or unknown IDs. Normal client permissions still apply.
It never changes the request, contacts the provider or reads transcripts.
The host can skip hooks on errors or in untrusted workspaces. Check actual
model selections after launch and treat billing controls separately.

Use the shared [conversation guidance](https://github.com/g-AI-org/swe-rules/blob/main/docs/models-and-agents.html#dialogue)
to offer direct user feedback where it would help. That choice is independent
of the model and the spending decision.

## Maintain the policy

Update the date, routing, model profiles and [changelog](CHANGELOG.md) together.
Keep exact model IDs separate from display names. Verify new aliases against a
live provider catalog and keep historical observations distinct from measured
data. Revisit the default when current evidence changes. A new ranking takes
effect on the next read of the files, without editing downstream prompts.

The selector uses the Python standard library. Validation also needs
`jsonschema`. Run `python3 validate.py` and `python3 -m unittest discover`
from this directory. Both run without model calls.

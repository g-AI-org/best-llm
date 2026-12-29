# Best LLM

Follow the [shared engineering rules](https://github.com/g-AI-org/swe-rules/blob/main/AGENTS.md)
(local sibling `../swe-rules/AGENTS.md`). This checkout
owns model preferences. Project requirements, user instructions and privacy
constraints apply to every choice.

- For selection, consult the current [policy](policy.json) through
  `python3 route.py TASK`. Use `--list` for task names. Match the actual
  deliverable. Routine coding, research, coordination and integration start
  economical. Price and eligibility must be checked separately.
- Before a new worker, read the [budget guide](https://github.com/g-AI-org/swe-rules/blob/main/docs/models-and-agents.html)
  (local sibling `../swe-rules/docs/models-and-agents.html`).
  Reuse a suitable session. Check the live catalog, host quota, scope and
  remaining budget. Use `route.py TASK --check ID --eligible ID ...`.
  No silent substitution or paid execution without authorization.
- For escalation, isolate the difficult part and provide the failed checks
  or the concrete capability gap. Follow `escalation` and `orchestration`
  in the policy for authorization, independent review, reporting and handoff.
- For changes, keep the dated order in `policy.json`, provider IDs and
  context hints in `profiles.json`, and history in `CHANGELOG.md`.
  Run `python3 validate.py` and `python3 -m unittest discover`.
  Never run paid comparisons to validate the policy.

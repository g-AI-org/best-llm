# Best LLMs

A standalone, lightweight, machine-readable model-selection policy for coding agents, AI orchestrators, and future software projects. It records personal, subjective model preferences as of a specific date—not universal benchmark results, provider price quotes, or API specifications.

## Current preferences — November 26, 2026

| User's model label | Relative cost tier | Subjective preference & best fit |
|---|---|---|
| **Grok 4.7** | Economy | Routine coding, testing, CI, documentation, scaffolding, and executing well-defined plans. Comparatively weaker reasoning. |
| **GPT-6.2 Sol** | Premium | Complex reasoning, architecture, planning, and independent review. Expensive. |
| **Claude Opus 5.5** | Premium | Difficult coding, complex implementation, systems programming, and deep debugging. Expensive. |
| **Gemini Neon** | Premium | Broad all-rounder for multidisciplinary tasks, full-stack work, and cross-repository integration. Expensive. |

These are subjective observations from personal use, not universal benchmark rankings. Provider-specific API model identifiers, exact prices, benchmark scores, and context-window sizes are intentionally omitted.

## Default economic & escalation strategy

- **Economy by default:** Delegate well-defined routine work to economical models (`Grok 4.7`).
- **Premium for leverage:** Reserve premium models for difficult decisions, architecture, complex implementation, cross-repository integration, and independent review.
- **Reuse existing agents:** Resume an existing agent when its scope and capability match; start a new one only for distinct scope, escalation, or independent review.
- **Evidence-based escalation:** Require reproducible evidence before escalating an existing agent (default threshold: **2 materially different unsuccessful attempts**). High-risk or highly uncertain tasks may justify a premium model immediately.
- **No silent substitution:** If a preferred model is unavailable in the active runtime, disclose that explicitly rather than silently substituting another model.
- **Independent review:** Require an independent reviewer for high-risk, security-critical, privileged, destructive, or irreversible implementations.

## Use in another orchestrator or project

Paste this short instruction into any new agent orchestrator so it consults this repository before recommending or assigning models:

> Before recommending or assigning models, read `AGENTS.md` and `policy.json` from `g-AI-org/best-llms` (or `~/gh/g-ai-org/best-llms/`). Select the most economical appropriate model, resume existing agents when scope and capability match, reserve premium models for high-leverage work, require reproducible evidence (default: 2 materially different failed attempts) before escalating, and require independent review for high-risk implementations. Never silently substitute an unavailable model—disclose unavailability instead. Explain every selection with task, resume/new, model label, reason, relative cost tier, acceptance criteria, and escalation trigger.

Pin a commit SHA when you want reproducible decisions across runs, or follow `main` to pick up updated preferences automatically without editing each project's instructions. Project-specific safety rules and explicit user instructions always take precedence.

## Repository files

- `README.md` — purpose, current preferences, and usage instructions.
- `AGENTS.md` — human-readable instructions for agent orchestrators.
- `policy.json` — canonical machine-readable model preferences, task routing, and escalation rules.
- `policy.schema.json` — JSON Schema (Draft 2020-12) for `policy.json`.
- `validate.py` — schema validation plus model-reference, role-coverage, and display-name consistency checks.
- `CHANGELOG.md` — dated history of preference and policy changes.
- `.github/workflows/validate.yml` — automated GitHub Actions validation on push and pull requests.

## Validation

Using a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install jsonschema
python validate.py
```

Or with `uv`:

```bash
uv run --with jsonschema python validate.py
```

## Maintenance

- Update `policy.json` (including `preferences_as_of`) and `CHANGELOG.md` whenever your preferences change, then run `validate.py`.
- Keep personal model labels separate from provider-specific API model IDs.
- Do not add unverified prices, benchmark scores, context-window claims, or credentials/API keys.
- Treat initial routing mappings and the 2-attempt escalation threshold as practical defaults to refine against real outcomes over time.

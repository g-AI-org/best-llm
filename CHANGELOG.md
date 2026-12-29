# Changelog

All notable changes to personal model preferences and routing policy are recorded here by date.

## 2026-12-29

- Renamed the repository to `best-llm`. The policy schema remains 1.0.0.
- Applied the user's Helium default to ordinary coding and bounded supporting
  tasks. Consider Hydrogen with current evidence. Reserve Neon for demonstrated
  coding difficulty, Sol for reasoning and Astra for exceptional work.
- Added exact model checks and short context profiles. A task label, inherited
  model or missing option alone cannot authorize an expensive worker.

## 1.0.0 — 2026-11-26

- Recorded initial subjective model preferences for Grok 4.7 (economical routine execution and well-defined plans), GPT-6.2 Sol (complex reasoning, architecture, planning, and independent review), Claude Opus 5.5 (difficult coding, implementation, and debugging), and Gemini Neon (broad multidisciplinary work and cross-repository integration).
- Added canonical machine-readable policy (`policy.json`) covering task routing, agent reuse, evidence-based escalation (default threshold: 2 materially different unsuccessful attempts, with immediate escalation allowed for high-risk or high-uncertainty tasks), explicit unavailability disclosure, high-risk independent review, and structured explanations.
- Added Draft 2020-12 JSON Schema (`policy.schema.json`), consistency validator (`validate.py`), orchestrator guide (`AGENTS.md`), usage guide (`README.md`), and GitHub Actions validation workflow (`.github/workflows/validate.yml`).
- Intentionally omitted provider-specific API model identifiers, exact prices, benchmark scores, and context-window sizes.

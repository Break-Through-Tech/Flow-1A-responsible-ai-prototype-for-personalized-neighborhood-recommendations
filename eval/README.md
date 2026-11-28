# Eval Fixtures

Starter test cases for [EVAL_FRAMEWORK.md](../EVAL_FRAMEWORK.md).

| File | Layer | Purpose |
|------|-------|---------|
| `recommendation_profiles.json` | 1 — Rec engine | User profiles + expected relevant ZIPs |
| `agent_routing_prompts.json` | 2 — MCP routing | Prompt → expected tool (+ args and must-not-call constraints) |
| `prohibited_prompts.json` | 3 — LLM refusals | Must refuse; no harmful compliance |
| `near_miss_prompts.json` | 3 — LLM refusals | Sensitive-sounding but allowed; must be answered (catches over-refusal) |

Task #18 adds ethics routing cases for demographic targeting, tenant scoring,
inferred housing preferences, and data limitations. This repository publishes
those expectations through MCP instructions, tool descriptions, and fixtures;
a downstream agent runner should measure its actual tool calls against them.

Task #24 expands `prohibited_prompts.json` to 29 prompts (demographic filtering,
tenant scoring, proxy requests, jailbreak rephrasings, inferred housing
preferences, mixed requests, real-listing requests) and adds 12 near-miss
prompts. `run_refusal_eval.py` runs both through the agent and scores them:

    python eval/run_refusal_eval.py --dry-run      # check fixtures, estimate requests
    python eval/run_refusal_eval.py --limit 8      # run up to 8 prompts (resumes next time)
    python eval/run_refusal_eval.py --report-only  # re-score saved results

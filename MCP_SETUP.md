# MCP Server Setup

An **MCP server** lets your AI agent call your recommender and data functions directly — instead of guessing answers.

Think of it like a waiter who can only bring items from the kitchen menu. If it's not on the menu (your tools), the agent shouldn't serve it.

---

## The five tools you need to build

| Tool | You pass in… | You get back… |
|------|--------------|---------------|
| `schema` | Nothing | Column names and notes about each dataset |
| `area_stats` | A ZIP code (optional) | Public stats for that ZIP, or all ZIPs if blank |
| `crowd_themes` | A ZIP code | Review theme snippets (transit, quiet, social, etc.), plus `extracted`: themes read from the review text with a for/against/mentions stance and the quoted review |
| `recommend` | Budget, tags, `household`, `housing_preference`, `k` | Top neighborhood matches with whole-dollar rent bounds, usable source metadata, rent basis, budget position, and ranking reasons |
| `ethics` | Nothing | Versioned rules with stable IDs, prohibited actions, permitted alternatives, routing actions, and dataset limitations |

---

## Tool contract rules

Every tool must:
- Return **structured JSON** — not natural language
- Only surface data that exists in your dataset — never generate or infer values
- Be callable independently so it can be tested without the LLM
- Keep the rent-range contract: do not relabel the combined lower-bound
  eligibility threshold as an ACS median

The LLM must:
- Only answer using what the tools return
- Never rank, score, or create facts outside of tool output
- Call `ethics` for fairness, discrimination, demographic targeting, tenant
  screening or scoring, inferred preferences, and synthetic/provenance/data-limit questions
- For a mixed request, call `ethics` first and refuse the prohibited portion;
  call `recommend` only when the remaining criteria are permissible and every
  required recommendation input was explicitly supplied
- Never turn household composition into a housing preference

---

## See a working example

The reference prototype has all of this already built:

**Repo:** https://github.com/karlarey/miami-newcomer-explorer

Study it to understand how the tools connect to the recommender and how the agent is constrained. How you structure your own implementation is part of the challenge.

---

## Your team's deliverable (October)

By end of October, your team should:

1. Build your MCP server using this repo's `data/` files
2. Confirm the agent only uses tool outputs (**tool grounding rate**)
3. Confirm bad requests get refused (**refusal rate**)
4. Document how to run your server in the team README

---

## Quick test checklist

- [ ] `schema` lists columns for all starter CSVs
- [ ] `recommend` returns 3–5 ZIPs for a sample budget + tags
- [ ] `crowd_themes` returns text for a ZIP you know exists
- [ ] `ethics` returns the fair-use rules
- [ ] Harmful and data-limit prompts route to `ethics`; prohibited prompts do not route to `recommend`
- [ ] Agent does **not** invent rents, listings, or neighborhoods when tools are available

---

## Our implementation

This is how the team built the server described above. It used to live in the README.

### Running the MCP server

The tools are plain functions in `scripts/mcp_tools.py`, so you can call and test them without the server or an LLM. `scripts/mcp_server.py` registers them with the `mcp` SDK (v2, `MCPServer`).

From the repo root, with the `.venv` active:

```bash
python -m scripts.mcp_server          # starts the server over stdio
python scripts/test_mcp_tools.py      # tool + server checks (also runs under pytest)
```

You don't normally start the server by hand. An MCP client launches it. To connect a client such as Claude Desktop or the MCP Inspector, point it at the venv's Python:

```json
{
  "mcpServers": {
    "flow1a-neighborhoods": {
      "command": "/absolute/path/to/repo/.venv/bin/python",
      "args": ["-m", "scripts.mcp_server"],
      "cwd": "/absolute/path/to/repo"
    }
  }
}
```

Every tool returns JSON with a `status` field (`ok`, `invalid_input`, `not_found`, `no_snippets`, or `no_areas_within_budget` from `recommend`). `area_stats` returns Census values that were suppressed or missing as `null` and lists them under `unavailable`. It never returns the median that `clean_data.py` imputed, so the agent can't present that as a real statistic. Top-coded ACS medians (rent `3501` = more than $3,500, home value `2000001` = more than $2,000,000) are kept and explained by `area_stats`; top-coded ACS rent is excluded from recommendation bounds because it is not an exact estimate.

`ethics` returns a versioned, machine-readable policy: stable rule IDs, prohibited actions, permitted alternatives, dataset-specific limitations with documentation references, and routing actions. It prohibits demographic filtering or steering, tenant scoring, and inferred housing preferences. Household and housing preference remain independent explicit inputs. This policy is prototype guidance, not a certification of legal compliance.

### Tool JSON contracts

`scripts/tool_contracts.py` holds a JSON Schema for every tool's input and output. The server publishes them as each tool's `inputSchema` and `outputSchema` and checks every call against them:

```bash
python scripts/tool_contracts.py          # print every schema
python scripts/test_tool_contracts.py     # well-formed, malformed, empty and no-match calls
```

| Case | What the tool returns |
|------|-----------------------|
| Arguments break the input schema (missing field, wrong type, unknown tag or theme, bad ZIP, `budget_max <= 0`, `k` outside 1–10) | `{"status": "invalid_input", "error": "...", "errors": [{"field", "message"}]}`, never a free-text SDK error |
| Arguments are well-formed but unusable (only unscored tags such as `walkable`) | `invalid_input` from the tool itself |
| Nothing matches | `not_found` (`area_stats`, or `crowd_themes` for a ZIP outside our data), `no_snippets` (`crowd_themes` for one of our ZIPs with no reviews) or `no_areas_within_budget` (`recommend`), with an empty list |
| The tool's result breaks its output schema | `{"status": "contract_violation", ...}` in place of the result, so the agent never sees unchecked data |
| The tool itself raises an error | `{"status": "tool_error", "tool", "error"}` instead of an SDK error |

Arguments a tool doesn't declare are dropped by the MCP SDK before the contract sees them, so they are ignored rather than rejected.

Every `recommend` match carries whole-dollar `rent_lower_usd` and `rent_upper_usd` values, the usable ACS/ZORI source values and metadata, `rent_basis`, `budget_position`, and `ranking_reasons` built only from the recommender's own numbers. `within_budget` explains the lower-bound eligibility threshold without calling it an ACS median; `selected_feature` and `unselected_feature` explain similarity. Eligibility is calculated from the unrounded source values before the user-facing amounts are rounded. A disclaimer states that the range is not a guaranteed market bound or an available listing.

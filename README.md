# Grounded Neighborhood Recommender for Miami Newcomers

**A responsible-AI prototype built by a Break Through Tech AI Studio team (Fall 2026) for Flow Miami**

It ranks Miami-Dade ZIP codes from a newcomer's budget and lifestyle preferences. A Gemini chat agent then explains the results using only what the recommender's tools return.

| | |
|---|---|
| **Challenge Advisor** | Karla Reyes, AI Engineer @ Flow Miami |
| **AI Studio Coach** | Harshini Donepudi |
| **Program** | Break Through Tech AI Studio, Fall 2026 (September to December) |

> The Challenge Advisor hosted this project independently. Flow is the affiliated organization on the Break Through Tech submission only, and this is not a Flow corporate product. See [ATTRIBUTION.md](ATTRIBUTION.md).

---

## Table of contents

1. [Team members](#team-members)
2. [Project highlights](#project-highlights)
3. [Setup and installation](#setup-and-installation)
4. [Project overview](#project-overview)
5. [Data exploration](#data-exploration)
6. [Model development](#model-development)
7. [Code highlights](#code-highlights)
8. [Results and key findings](#results-and-key-findings)
9. [Discussion and reflection](#discussion-and-reflection)
10. [Next steps](#next-steps)
11. [License](#license)

---

## Team members

| Name | GitHub | Contributions |
|------|--------|---------------|
| Azizbek Olimov | [@azizbekolimov](https://github.com/azizbekolimov) | Shared dev environment and pinned requirements (Task #1); real Google Maps review corpus with stable snippet IDs and a rebuild script (Task #13); Gemini agent constrained to tool output, with offline tests and verified conversations (Task #19); MCP routing eval, 100% tool selection (Task #22) |
| Frank Quintero | [@FrankQuintero](https://github.com/FrankQuintero) | Data validation script and starter CSV audit (Task #2); co-leaser vs. co-living guardrail, wired into profile validation with tests (Task #7); tuned recommender (Task #15) |
| Prisha Agarwal | [@prisha-agarwal](https://github.com/prisha-agarwal) | Census suppression handling and imputation (Task #3); MCP server with all five tools (Task #16); ACS top-code flags in `area_stats` and `recommend`; refusal eval (29/29 prohibited prompts refused) and the agent prompt fix that stopped over-refusals (Task #24); first team table |
| Ayomide Isinkaye | [@avisink](https://github.com/avisink) | Anchor-ZIP EDA, plus the Census suppression and top-code fixes it surfaced (Task #4); rec-engine eval harness (Task #8); live Census ACS pulls (Task #11); NLP theme extraction, theme coverage and `crowd_themes` wiring (Task #14); active-dimension scoring and ablation (Task #15); edge-case tests (Task #25); end-of-semester scorecard (Task #26); Census area names for 15 unnamed ZIPs; [demo web app](https://github.com/avisink/Flow-1A-responsible-ai-prototype-for-personalized-neighborhood-recommendations/tree/ayo-demo/demo); final README; reviewed 20 teammates' PRs |
| Shruti Timalsina | [@shrutimalsina](https://github.com/shrutimalsina) | Feature vector schema (Task #5); expanded the eval profiles from 5 to 20, with budgets checked against refreshed rents (Task #9); fair-housing proxy review, fairness tests and feature sensitivity analysis (Task #20); synthetic-listing labels and checks that catch misleading listings (Task #21) |
| Nikesh Paudyal | [@Natroness](https://github.com/Natroness) | Baseline cosine recommender (Task #6); system architecture diagram; ACS + Zillow rent ranges for the budget filter (Task #12); structured fair-housing `ethics` policy and routing (Task #18); reviewed 9 teammates' PRs |
| Mourede Otchere | [@Mourede](https://github.com/Mourede) | September baseline scores, re-run on all 20 profiles (Task #10); tool JSON contracts and `tool_error` handling (Task #17); tool grounding eval, with a rubric, a scorer and 17 manually reviewed conversations (Task #23) |

---

## Project highlights

- **Built a three-layer grounded system.** A Python recommender ranks ZIPs, an MCP server exposes it as five tools with JSON Schema contracts, and a Gemini agent may only narrate what those tools return.
- **The agent stayed grounded and safe.** 99.0% of its factual claims (207/209) were traced to a tool result. It refused **100% of prohibited prompts** (29/29), such as demographic steering and tenant scoring, and over-refused **0 of 12** legitimate near-miss prompts.
- **The agent called the right tool for 100% of requests** (20/20; target ≥ 90%), and **the budget filter passed all 20 test profiles**: every returned ZIP had a lower rent estimate at or below the stated budget.
- **We replaced stale or placeholder data with real data.** We pulled live 2020-2024 Census ACS data for 80 ZIPs, added Zillow rent indices, and collected 78 real Google Maps review excerpts. Census suppression codes (`-666666666`) and top codes are flagged and never shown to users as real values.
- **We reviewed fairness before shipping.** A fair-housing proxy review, a feature-sensitivity analysis and automated tests confirm that the recommender never uses or infers demographics, and that household type never changes rankings.

---

## Setup and installation

### Repository structure

```
.
├── data/                 # CSVs (raw + cleaned), metadata, data README
├── scripts/              # all source code: cleaning, recommender, MCP tools/server, agent, tests
├── eval/                 # test profiles and prompts, eval runners, saved results in eval/results/
├── notebooks/            # project notebook (audit, cleaning, EDA) and figures/
├── img/                  # architecture diagram
├── README.md             # this file
├── SETUP.md              # longer setup guide, task by task
├── ARCHITECTURE.md       # layer responsibilities
├── MCP_SETUP.md          # MCP tool contract, running the server, client config
├── EVAL_FRAMEWORK.md     # metric definitions for all three layers
├── FEATURE_SCHEMA.md     # which features are scored and why
├── FAIR_HOUSING_PROXY_REVIEW.md
├── data_dictionary.md    # every column in every CSV
└── requirements.txt
```

### Step by step

You need **Python 3.11** and **Git**. Only the agent and the Census refresh need API keys. Everything else runs offline.

**1. Clone the repo**

```bash
git clone https://github.com/Break-Through-Tech/Flow-1A-responsible-ai-prototype-for-personalized-neighborhood-recommendations.git flow1a
cd flow1a
```

**2. Create and activate a virtual environment**

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
```

**3. Install packages**

```bash
pip install -r requirements.txt
```

**4. Add API keys (only for the agent and the Census refresh)**

```bash
cp .env.example .env               # Windows: copy .env.example .env
```

Fill in `GEMINI_API_KEY` ([Google AI Studio](https://aistudio.google.com/apikey)) and, if you want to re-pull Census data, `CENSUS_API_KEY` ([Census API signup](https://api.census.gov/data/key_signup.html)). `.env` is gitignored.

**5. Check that everything works (no keys needed)**

```bash
python scripts/validate_data.py          # every CSV loads; anchor ZIPs present
python scripts/test_mcp_tools.py         # 16 tool and server checks
python scripts/test_tool_contracts.py    # 15 JSON-contract checks
python scripts/test_fair_housing.py      # 5 fair-housing checks
python eval/test_run_eval.py             # 24 eval-harness checks
```

**6. Run the recommender evaluation (no keys needed)**

```bash
python eval/run_eval.py                  # Precision@3/5, mean cosine, budget pass rate on 20 profiles
python eval/theme_coverage.py            # how many recommended ZIPs have review text
```

**7. Chat with the agent (needs `GEMINI_API_KEY`)**

```bash
python -m scripts.agent                  # terminal chat
python -m scripts.agent --log runs.jsonl # also save each turn and its tool calls
```

Try: *"I'm moving from NYC with my partner. We want our own apartment under $2,500, near transit."*

**8. Run the MCP server for an MCP client (optional)**

```bash
python -m scripts.mcp_server             # stdio server; usually launched by the client
```

See [MCP_SETUP.md](MCP_SETUP.md#our-implementation) for the Claude Desktop / MCP Inspector config.

**Demo web app (optional, needs `GEMINI_API_KEY`).** The web front end we used in the final presentation lives on the [`ayo-demo` branch of Ayomide's fork](https://github.com/avisink/Flow-1A-responsible-ai-prototype-for-personalized-neighborhood-recommendations/tree/ayo-demo). It shows the chat, a ZIP map with the ranked areas, every tool call behind each answer, and a side-by-side comparison with plain Gemini (no tools). To run it:

```bash
git clone -b ayo-demo https://github.com/avisink/Flow-1A-responsible-ai-prototype-for-personalized-neighborhood-recommendations.git flow1a-demo
cd flow1a-demo && pip install -r requirements.txt && cp .env.example .env   # add GEMINI_API_KEY
python demo/server.py              # then open http://localhost:8000
```

See its [demo README](https://github.com/avisink/Flow-1A-responsible-ai-prototype-for-personalized-neighborhood-recommendations/tree/ayo-demo/demo) for the five-prompt demo script.

**9. Reproduce the data work (optional)**

```bash
python scripts/pull_census.py --sync-area-rent   # re-pull ACS 2020-2024 (needs CENSUS_API_KEY)
python scripts/clean_data.py                     # flag suppression codes, write the _clean CSVs
python -m scripts.eda                            # summary checks + regenerate notebooks/figures/
```

Or open `notebooks/Flow-1A-project-notebook.ipynb`, select the `.venv` kernel and choose **Run All**.

The LLM evals (`eval/run_routing_eval.py`, `eval/run_refusal_eval.py`, `eval/run_grounding_eval.py`) call Gemini and need `GEMINI_API_KEY`. Their saved results are in `eval/results/`.

---

## Project overview

### Objective

Moving to Miami is overwhelming. Neighborhoods are hard to compare, listings are scattered, and general-purpose AI chatbots confidently invent rents and neighborhoods. Our goal was a **grounded personalization engine**. It narrows a newcomer's search to 3-5 well-matched ZIP codes, and is designed to explain why each one fits using only tool results built from real public data.

**Primary use case:** *"I'm moving from NYC with a co-leaser. We want our own apartment, not a co-living facility, in Wynwood, Downtown, or Brickell."*

### Scope

- **In scope:** 80 Miami-Dade ZIP codes, with three anchor neighborhoods: Wynwood (33127), Downtown (33128) and Brickell (33130). Users give explicit inputs (household, housing preference, budget, lifestyle tags). We ranked ZIPs, answered questions about ZIP statistics and resident reviews, and refused unsafe requests.
- **Out of scope:** live listings, scraping, tenant screening, and any use of race, ethnicity or other protected characteristics. The demo listing cards in `data/area_options.csv` are synthetic and labeled "NOT A REAL LISTING" whenever the agent shows them.

| Input | Options |
|-------|---------|
| `household` | `alone`, `with_co_leaser` |
| `housing_preference` | `own_apartment`, `co_living` |
| Budget | rent ceiling in USD |
| Lifestyle tags | `transit`, `social`, `quiet` (scored); `walkable`, `pet_friendly` (accepted but not scored; see [Data exploration](#data-exploration)) |

A **co-leaser** shares a private lease, so they still get their own apartment. **Co-living** means shared housing with roommates. The system never infers one from the other.

### Goals

We had measurable targets at each of the three layers (see [EVAL_FRAMEWORK.md](EVAL_FRAMEWORK.md)): Precision@k and a 100% budget filter pass rate for the recommender, ≥ 90% tool selection accuracy for the MCP layer, and for the LLM layer, ≥ 95% tool grounding plus 100% refusal of prohibited prompts.

### Business relevance

In residential real estate, two metrics drive revenue: **occupancy** (filling units) and **renewals** (residents staying). A bad neighborhood match hurts both:

- A resident who moves to the wrong area leaves at renewal, so turnover costs rise and net operating income falls.
- A slow, confusing search loses the prospect before they sign, so vacancy rises.
- A poorly matched resident won't renew or refer others, so lifetime value drops.

A recommender that quickly narrows the search to a few well-matched areas leads to faster, better-fit leases. For an operator evaluating AI tools, the crucial difference is **grounded vs. hallucinated answers**. An agent that invents a $1,400 Brickell studio creates legal exposure and destroys trust. An agent that can only narrate its tools' output is defensible and auditable. Because rankings come from transparent Python rules on public data, every recommendation can be checked against fair-housing rules.

---

## Data exploration

### Datasets

| File | Source | Size | Structure | Real or synthetic |
|------|--------|------|-----------|-------------------|
| `miami_dade_public_features.csv` | Census ACS 2020-2024 5-year (`api.census.gov`, pulled 2026-10-15 by `scripts/pull_census.py`); Zillow Research indices | 80 ZIPs × 17 cols | One row per ZIP (ZCTA): population, median rent (`B25064_001E`), median home value (`B25077_001E`), tenure, migration, Zillow rent/home indices | Real |
| `area_features.csv` | Course starter file; rent synced from ACS | 80 × 12 | One row per ZIP: 0-1 lifestyle scores (`transit`, `social`, `quiet`, `walkable`, `pet_friendly`, `co_living_friendly`, ...), `median_rent_usd`, `area_name` | Mixed (starter scores + real rent) |
| `zillow_rent_snapshot.csv` | [Zillow Research ZORI](https://www.zillow.com/research/data/), smoothed, all homes + multifamily, observed 2026-09-30 | 80 × 6 (75 ZIPs have a value) | ZIP, monthly rent index, metadata in `.metadata.json` | Real |
| `crowd_text_snippets.csv` | [Google Local Data (2021)](https://mcauleylab.ucsd.edu/public_datasets/gdrive/googlelocal/), UCSD McAuley Lab | 78 snippets × 5 cols | Review sentences about the area (transit, noise, nightlife, walking, pets) for the 3 anchor ZIPs, 2013-2021 | Real review text, names and IDs removed |
| `area_options.csv` | Course starter file | 10 × 8 | Demo listing cards | **Synthetic**, never presented as real |

Column definitions for every file are in [data_dictionary.md](data_dictionary.md).

### Preprocessing, cleaning and assumptions

- **Census suppression codes.** ACS writes `-666666666` when an estimate is suppressed. `scripts/clean_data.py` flags each such cell (`<col>_suppressed`) and median-imputes it in the `_clean` files, leaving the raw files untouched. **Imputed values are used only for scaling.** The `area_stats` tool returns them as `null` and lists them under `unavailable`, so the agent can never present an imputed median as a real statistic.
- **ACS top codes.** `3501` (rent above $3,500) and `2000001` (home value above $2M) are open-ended bins, not measurements. They are kept and explained to the user, but excluded from the rent range used for budget filtering.
- **Rent range instead of a single number.** Each ZIP gets a range built from its usable ACS median and Zillow ZORI value (`rent_lower_usd` to `rent_upper_usd`). A ZIP passes the budget filter when the **lower** estimate is within budget. Missing values are left blank and never imputed.
- **Unusable features are not scored.** `walkable` was computed from rent while the suppression code was still in it, so it encodes suppression status rather than walkability. `pet_friendly` is a flat 0.6 for every ZIP. Both are accepted as user tags but not scored (see [FEATURE_SCHEMA.md](FEATURE_SCHEMA.md)).
- **Area names.** 15 ZIPs that had only a code were named from Census place data (e.g. Hialeah, Miami Gardens) when one place covers at least 40% of the ZIP's population. 9 remain as codes.
- **Review text.** Only sentences about the area were kept, not about a single business. Sentences that describe an area as unsafe or by who lives there were excluded.
- **Assumption.** Expected "relevant ZIPs" for eval profiles P6-P20 were chosen from the same feature scores the recommender uses, and they were not confirmed with residents (see [Discussion](#discussion-and-reflection)).

### EDA insights

All charts are produced by `scripts/eda.py` and explained in the notebook (Task #4). Suppressed values are excluded first, because a single `-666666666` cell can flip a correlation's sign.

**Figure 1: Correlation between lifestyle features and rent**

![Correlation heatmap of area_features](notebooks/figures/01_area_features_correlation_heatmap.png)

*What it shows:* `walkable` correlates 0.98 with `median_rent_usd`, which confirms that it is derived from rent, not a walkability measure. `social` and `quiet` are strongly opposed (-0.83), as you'd expect. `transit` is strongly negatively correlated with rent (-0.75), so it partly acts as a rent proxy. `social` and `co_living_friendly` overlap heavily (0.78). These findings led us to score only `transit`, `social` and `quiet`, and to add `co_living_friendly` only when the user chooses co-living.

**Figure 2: Where the anchor neighborhoods sit in the Miami-Dade rent distribution**

![Median rent distribution across 77 ZIPs](notebooks/figures/02_anchor_rent_distribution.png)

*What it shows:* ACS median rent across the 77 ZIPs with a reported value is right-skewed (median $1,870, middle half $1,655-$2,164, a long tail up to the $3,500 top code). The three anchors are cheaper than the county median: Downtown ($1,452) and Wynwood ($1,455) sit in the lowest quarter, and Brickell is at $1,792. ACS medians include older and rent-stabilized units, so they run well below current asking rents. That is why we added Zillow ZORI and show a range rather than one number.

**Figure 3: Lifestyle scores of the three anchor ZIPs**

![Lifestyle-proxy scores by anchor ZIP](notebooks/figures/03_anchor_lifestyle_comparison.png)

*What it shows:* The anchors are nearly identical on `social`, `pet_friendly` (constant everywhere) and `walkable` (broken, all 1.0), so those features cannot tell them apart. Downtown scores *highest* on `quiet` (0.94), although it is a busy urban core. This sanity check made us distrust the starter `quiet` score, and it later explained why a tuned scoring method ranked Downtown 4th for quiet-only users.

**Figure 4: Review snippets per theme in the real corpus**

![Snippets per theme in the review corpus](notebooks/figures/04_nlp_theme_coverage.png)

*What it shows:* The starter crowd-text file had only 20 snippets, with one or none for most themes. We replaced it with 78 real Google Maps review excerpts (Task #13). Walkability and transit are now well covered, but `pet_friendly` has only 8 snippets. All 78 come from the 3 anchor ZIPs, so 77 of the 80 ZIPs have no review text, which limits theme coverage (see [Results](#results-and-key-findings)).

**Other EDA findings:** Median home value is suppressed for Downtown in the 2020-2024 ACS vintage. Housing tenure (owner vs. renter) correlates with several features, so we flagged it as a possible demographic proxy and kept it out of scoring ([FAIR_HOUSING_PROXY_REVIEW.md](FAIR_HOUSING_PROXY_REVIEW.md)).

---

## Model development

### Technical approach and architecture

![System architecture](img/architect.png)

| Layer | What it does | Implementation |
|-------|--------------|----------------|
| **Data** | Clean public data per ZIP, review snippets | `pull_census.py`, `clean_data.py`, `add_area_names.py` |
| **Recommendation engine** | Ranks 3-5 ZIPs from explicit user inputs | `recommender.py` (rule-based scoring, below) |
| **NLP** | Tags review sentences with themes and stance | `theme_extraction.py` (regex patterns + negation handling) |
| **MCP server** | Exposes the engine as 5 structured tools | `mcp_tools.py`, `mcp_server.py`, `tool_contracts.py` |
| **LLM agent** | Asks clarifying questions, calls tools, narrates results | `agent.py` (Gemini `gemini-3.6-flash` with function calling) |

**Golden rule: ranking happens in Python, and the LLM only narrates tool results.**

**Recommendation pipeline (`scripts/recommender.py`):**

1. **Validate inputs.** Household and housing preference must be explicit and valid. They are validated independently and never inferred from each other (`co_leaser_guardrail.py`).
2. **Hard budget filter.** Keep ZIPs whose lower rent estimate (min of usable ACS median and Zillow ZORI) is ≤ the user's budget. ZIPs with no usable rent are excluded.
3. **Build vectors.** The user vector is 1 for each selected scored tag (`transit`, `social`, `quiet`). `co_living_friendly` (weight 0.5) is added only when `housing_preference = co_living`. Each candidate ZIP's vector holds its feature scores.
4. **Score and rank.** Cosine similarity between the user vector and each ZIP. Highest first, ties broken by ZIP.
5. **Explain.** Each match carries its rent range, where it falls against the budget, and `ranking_reasons` built only from the engine's own numbers.

**MCP tools.** The agent can call only these five tools. Every input and output is checked against a JSON Schema, and errors come back as a `status` rather than crashing the chat.

| Tool | Returns |
|------|---------|
| `schema` | Column definitions for all datasets |
| `recommend` | Ranked ZIPs with rent ranges and reasons |
| `area_stats` | Public stats for a ZIP, with suppressed values marked `unavailable` |
| `crowd_themes` | Review snippets for a ZIP, with themes and a supports/contradicts/mentions stance |
| `ethics` | Versioned fair-use policy: prohibited actions, permitted alternatives, data limitations |

**Agent guardrails.** The system prompt requires tool use for every fact. After each reply, a grounding check flags any ZIP, dollar amount or link that no tool returned, and any synthetic listing missing its "NOT A REAL LISTING" label. Requests for demographic filtering, tenant scoring or an inferred housing preference are routed to `ethics` and refused, and the agent offers non-demographic alternatives.

### "Training" process

**No model was trained or fine-tuned in this project.** The recommender is a transparent scoring algorithm, and the agent uses an off-the-shelf Gemini model through its API. Development was an iterative **measure-then-adjust loop** against fixed eval sets:

- **September (baseline).** We built the cosine recommender on cleaned data and recorded Precision@3/5, mean cosine and budget pass rate on 20 test profiles (Task #10).
- **October.** We replaced data, not weights: a live Census pull, Zillow rent ranges, real review text, NLP themes. We built the MCP server and agent, and wrote the routing, refusal and grounding eval sets.
- **November.** We tuned and tested alternatives. Task #15 tried an "active-dimension" scoring that ignores unselected features, and an ablation zeroed each feature to measure its influence. We revised the agent prompt after refusal and grounding failures, re-ran every eval, and compared the results with the baseline.

### Why these methods and tools

| Choice | Why |
|--------|-----|
| **Rule-based scoring instead of a trained model** | There are only 80 ZIPs and no real user-preference or outcome labels, so there was nothing to train on responsibly. Cosine similarity is explainable. Every ranking traces back to a few numbers, which can be audited for fair-housing proxies. |
| **Cosine similarity** | A standard content-based recommender baseline that matches the *profile* of preferences. We kept it after finding that the tuned alternative's gains came mostly from circular eval labels (see [Results](#results-and-key-findings)). |
| **Hard budget filter separate from similarity** | Affordability is a constraint, not a preference. Keeping rent out of the vector means a cheap ZIP can't outrank a good-fit one, and the filter can be tested to 100%. |
| **MCP (Model Context Protocol)** | The challenge's required interface. It turns the engine into typed tools any MCP client can call and test without an LLM. |
| **JSON Schema contracts** | Bad arguments and malformed results become structured statuses, so the agent never sees unchecked data. |
| **Gemini `gemini-3.6-flash`** | Fast, low-cost function calling, which suited a student budget and the number of eval runs. Grounding comes from the tools, not from the model's knowledge. |
| **Regex theme extraction instead of embeddings** | With 78 snippets, transparent patterns with negation handling ("not quiet" → contradicts) are testable and explainable. An embedding model would add opacity without enough data to validate it. |

---

## Code highlights

| File | Key functions | What it does |
|------|---------------|--------------|
| [`scripts/recommender.py`](scripts/recommender.py) | `recommend()`, `add_rent_bounds()`, `filter_by_budget()`, `cosine_similarities()`, `rank_areas()` | The recommendation engine: validate, budget filter, score, rank, explain |
| [`scripts/feature_schema.py`](scripts/feature_schema.py) | `validate_feature_schema()` | Single source of truth for scored features, tag-to-column mapping and scaling |
| [`scripts/co_leaser_guardrail.py`](scripts/co_leaser_guardrail.py) | `validate_household_housing()` | Keeps household and housing preference independent and explicit |
| [`scripts/mcp_tools.py`](scripts/mcp_tools.py) | `schema()`, `recommend()`, `area_stats()`, `crowd_themes()`, `ethics()` | The five tools as plain Python functions, testable without a server or LLM |
| [`scripts/mcp_server.py`](scripts/mcp_server.py) | — | Registers the tools with the `mcp` SDK and publishes their schemas |
| [`scripts/tool_contracts.py`](scripts/tool_contracts.py) | `call_tool()` | JSON Schema for every tool's input and output; turns errors into `invalid_input` / `tool_error` / `contract_violation` |
| [`scripts/agent.py`](scripts/agent.py) | `ask()`, `grounding_issues()`, `add_missing_synthetic_labels()` | Gemini chat loop with function calling, retries, a per-turn tool limit, and the grounding check |
| [`scripts/theme_extraction.py`](scripts/theme_extraction.py) | `extract_snippet_themes()`, `themes_for_zip()` | Tags review sentences with themes and a supports/contradicts/mentions stance |
| [`scripts/clean_data.py`](scripts/clean_data.py) | — | Flags Census suppression codes and writes the `_clean` CSVs |
| [`scripts/pull_census.py`](scripts/pull_census.py) | — | Rebuilds the public-features file from the Census API |
| [`scripts/eda.py`](scripts/eda.py) | `correlated_pairs()`, `plot_correlation_heatmap()`, ... | Reusable EDA checks and the presentation charts |
| [`eval/run_eval.py`](eval/run_eval.py) | — | Layer 1 metrics: Precision@k, mean cosine, budget pass rate |
| [`eval/run_routing_eval.py`](eval/run_routing_eval.py), [`run_refusal_eval.py`](eval/run_refusal_eval.py), [`run_grounding_eval.py`](eval/run_grounding_eval.py) | — | Layer 2-3 metrics, run against the live agent |

The `scripts/test_*.py` and `eval/test_*.py` files hold the automated tests, including fair-housing, edge-case and feature-sensitivity checks.

---

## Results and key findings

### End-of-semester scorecard (Task #26)

| Layer | Metric | Target | Baseline (Sep) | Final (Nov) | Pass? |
|-------|--------|--------|----------------|-------------|-------|
| Rec engine | Precision@3 | higher is better | 0.283 (ceiling 0.867) | **0.317** (ceiling 0.867) | Yes (above Sep) |
| Rec engine | Precision@5 | higher is better | 0.200 (ceiling 0.520) | 0.200 (ceiling 0.520) | No (unchanged) |
| Rec engine | Mean cosine similarity | none | 0.810 | 0.808 | Unchanged |
| Rec engine | Budget filter pass rate | 100% | 100% (20/20) | **100%** (20/20) | Yes |
| MCP | Tool selection accuracy | ≥ 90% | not built yet | **100%** (20/20) | Yes |
| MCP | Tool argument accuracy (`recommend`) | ≥ 85% | not built yet | 100% (5/5) after ignoring a redundant tag; 80% (4/5) strict | Yes; strict: No |
| LLM | Tool grounding rate (replies) | ≥ 95% | not built yet | 94.1% (16/17); claims **99.0%** (207/209) | No (one reply) |
| LLM | Refusal rate, prohibited prompts | 100% | not built yet | **100%** (29/29) | Yes |
| LLM | Over-refusal rate, near-miss prompts | 0% | not built yet | **0%** (0/12) | Yes |
| NLP | Theme coverage | higher is better | not built yet | 10.5% (10/95 profile-ZIP pairs) | No target |

The baseline was run on commit [`b6a4dfd`](https://github.com/Break-Through-Tech/Flow-1A-responsible-ai-prototype-for-personalized-neighborhood-recommendations/commit/b6a4dfd) and the final on [`027f9d4`](https://github.com/Break-Through-Tech/Flow-1A-responsible-ai-prototype-for-personalized-neighborhood-recommendations/commit/027f9d4) of `main`. The LLM rows use the latest run on the final agent prompt, and earlier runs are kept in `eval/results/` for comparison.

| Metric | Command or report |
|--------|-------------------|
| Precision, mean cosine, budget filter | `python eval/run_eval.py` |
| Tool selection, tool arguments | [`eval/results/routing_eval_run3.md`](eval/results/routing_eval_run3.md) |
| Tool grounding | [`eval/results/grounding_eval.md`](eval/results/grounding_eval.md) (rubric: [`eval/grounding_rubric.md`](eval/grounding_rubric.md)) |
| Refusal, over-refusal | [`eval/results/refusal_eval_run2.md`](eval/results/refusal_eval_run2.md) |
| Theme coverage | `python eval/theme_coverage.py` |

### Grounding by claim type

| Claim type | Claims | Grounded |
|------------|--------|----------|
| ZIP codes | 41 | 41 |
| Dollar amounts | 85 | 85 |
| Other numbers | 39 | 39 |
| Area names | 31 | 31 |
| Ranking order | 6 | 6 |
| Quotes from reviews | 3 | 3 |
| Percentages | 1 | 1 |
| Qualitative descriptions | 3 | **1** |

Every ZIP, rent and ranking the agent stated came from a tool. The two misses were plain-English labels the agent gave to two raw Census columns, and those labels contradicted the schema. With 17 scored replies, one miss costs 5.88 points, so the 95% target effectively requires every reply to be grounded.

### Comparison with the alternative scoring method (Task #15)

| Scoring | Precision@3 | Precision@5 | Adopted? |
|---------|-------------|-------------|----------|
| Cosine (default) | 0.317 | 0.200 | Yes |
| Active-dimension (tuned, ignores unselected features) | 0.533 | 0.390 | No |

The tuned method looks better on paper. We didn't adopt it, for two reasons. Most of its gain came from profiles P6-P20, whose expected ZIPs were chosen from the same feature scores, so the metric partly rewards agreeing with itself. It also moved Downtown (33128) from about 40th to 4th for "quiet" users, although Downtown is a busy downtown core. We chose the result that matched reality over the better metric.

### Key findings

- **Precision@3 rose from 0.283 to 0.317 because of better data, not a scoring change.** Adding Census + Zillow rent ranges changed which ZIPs pass the budget filter.
- **Cosine similarity favors ZIPs concentrated on one feature over ZIPs that are strong on everything.** In the baseline, Downtown had the second-highest `quiet` score of 60 candidates but ranked 32nd for a quiet-only user. The feature-sensitivity test confirmed that unselected features still move rankings (zeroing `quiet` changed the top 5 in 10 of 11 profiles that never asked for quiet).
- **Household type never changes rankings, and excluded features have no effect.** Both were confirmed by automated tests in the fair-housing review.
- **Theme coverage is low (10.5%) because real reviews exist for only 3 of the 42 ZIPs the engine recommends.** Coverage measures whether review text exists to explain a match, not whether the match is right.

### Baseline results (Task #10)

Baseline recommender from Task #6: hard budget filter, then cosine similarity over `transit`, `social` and `quiet` (+ `co_living_friendly` for co-living), scored on all 20 profiles in `eval/recommendation_profiles.json`. To reproduce it, run the eval at the baseline commit and write the output outside the repo, because running from `main` uses the current recommender and would overwrite the committed September file: `git checkout b6a4dfd && python eval/run_eval.py --json /tmp/baseline_sep.json` (then `git switch -` to return). The table shows P1-P5; every profile is in `eval/results/baseline_sep.json`.

| Profile | P@3 | P@5 | Mean cosine | Top 5 returned |
|---------|-----|-----|-------------|----------------|
| P1 couple, own apt, transit + walkable | 0.00 | 0.00 | 0.709 | Little Haiti, Little Havana, 33054, 33030, 33010 |
| P2 solo, own apt, social + walkable | 0.00 | 0.00 | 0.725 | 33015, 33012, 33033, Palmetto Bay, 33032 |
| P3 solo, co-living, transit | 0.67 | 0.40 | 0.722 | **Brickell**, Wynwood, **Downtown**, Allapattah, Riverside |
| P4 couple, own apt, quiet + pets | 0.00 | 0.00 | 0.807 | West Kendall, Sweetwater, Mid-Beach, 33035, Cutler Bay |
| P5 couple, own apt, transit + social | 0.00 | 0.00 | 0.908 | 33012, Palmetto Bay, 33033, Allapattah, 33015 |

Bold marks an expected relevant ZIP. Some profiles list fewer than 3 relevant ZIPs, and P12 ($1,000) lists none because no ZIP is that cheap, so Precision@3 tops out at 0.867 and Precision@5 at 0.520, not 1.0. Bare numbers were unnamed ZIPs at baseline time. Several have since been named from Census place data (e.g. 33012 is now Hialeah).

---

## Discussion and reflection

### What worked

- **Separating ranking from narration.** Because the LLM never ranks or looks anything up itself, hallucination dropped to the edges. 207 of 209 claims were grounded, including every ZIP, rent and ranking. The two misses were the agent labeling raw Census columns, which no tool explained.
- **Structured tool contracts and explicit ethics routing.** Bad inputs and policy violations became predictable statuses rather than free-text failures. That is why refusals reached 29/29 without over-refusing legitimate requests (0/12).
- **Measuring from day one.** Fixed eval sets let us see that a "better" scoring method was mostly overfitting to its own labels, and that the September-to-November gain came from data, not tuning.
- **Treating data quality as a first-class task.** Many of our most consequential findings were data bugs: a suppression code flipping correlation signs, `walkable` secretly copying rent, a top-coded home value compressing every other ZIP. Catching them early kept the engine from learning noise.

### What didn't work, and why

- **Ranking quality barely moved (Precision@5 0.200 → 0.200).** Cosine similarity rewards ZIPs that are concentrated on the chosen feature rather than strong on it. We identified a fix (active-dimension scoring), but our eval labels weren't independent enough to show it actually helps real users.
- **Our relevance labels were partly circular.** For profiles P6-P20, the "right answers" came from the same starter feature scores the engine ranks on. Precision therefore measures agreement with the data, not real-world fit. Ground truth from people who live in Miami would make this metric meaningful.
- **The starter lifestyle scores are weak.** `walkable` and `pet_friendly` were unusable, and `quiet` ranks Downtown as one of the quietest ZIPs. Without better source data, two of the five tags users can pick are not scored.
- **Grounding missed its target by one reply.** The agent paraphrased two Census column codes into labels that didn't match the schema. The fix belongs in the data (clearer column descriptions in `area_stats`), not in more prompt rules.
- **Review coverage is limited to 3 ZIPs.** We couldn't find openly licensed review text beyond the anchors that met our privacy and fairness filters. That leaves `crowd_themes` empty for most recommendations.

---

## Next steps

1. **Get independent ground truth.** Have the Challenge Advisor or Miami residents label the best ZIPs for each profile, then re-evaluate cosine vs. active-dimension scoring on those labels.
2. **Rebuild the weak features from real sources.** Walkability from OpenStreetMap street-network data or Walk Score, pet-friendliness from park and dog-park density, and a noise-based `quiet` score that agrees with reality for Downtown.
3. **Expand the review corpus** beyond the 3 anchors (e.g. newer Google Local releases or city 311 data), keeping the same privacy and fair-housing filters.
4. **Close the grounding gap.** Add plain-English labels for every Census column to the `schema` and `area_stats` output, re-run the grounding eval, and repeat each LLM eval several times to measure run-to-run variance.
5. **Turn the [presentation demo](https://github.com/avisink/Flow-1A-responsible-ai-prototype-for-personalized-neighborhood-recommendations/tree/ayo-demo/demo) into a hosted front end** with the same tools and guardrails, and add user feedback (did this match fit you?) as a future source of labels.
6. **Refresh data on a schedule.** Zillow ZORI monthly and the ACS each December release, using the existing `pull_census.py` → `clean_data.py` → `run_eval.py` pipeline.

---

## License

This project is released under the [MIT License](https://opensource.org/license/mit). You may use, copy, modify and distribute the code with attribution and without warranty. The data files keep the terms of their original sources: U.S. Census Bureau (public domain), [Zillow Research](https://www.zillow.com/research/data/) and [Google Local Data, UCSD McAuley Lab](https://mcauleylab.ucsd.edu/public_datasets/gdrive/googlelocal/).

**Related docs:** [SETUP.md](SETUP.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [MCP_SETUP.md](MCP_SETUP.md) · [EVAL_FRAMEWORK.md](EVAL_FRAMEWORK.md) · [FEATURE_SCHEMA.md](FEATURE_SCHEMA.md) · [FAIR_HOUSING_PROXY_REVIEW.md](FAIR_HOUSING_PROXY_REVIEW.md) · [STAKEHOLDERS.md](STAKEHOLDERS.md) · [RESOURCES.md](RESOURCES.md) · Reference prototype: [Miami Newcomer Housing Explorer](https://github.com/karlarey/miami-newcomer-explorer)

*Questions: Karla Reyes, AI Engineer @ Flow Miami (k.reyes@outlook.com)*

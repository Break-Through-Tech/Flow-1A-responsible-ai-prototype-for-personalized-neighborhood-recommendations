# Data Dictionary

## miami_dade_public_features.csv

**Real public aggregate data** for Miami-Dade ZIP codes (ZCTAs). Pulled from Census ACS, migration tables, and Zillow Research-style indices.

**Source and vintage (Task #11).** The `B*` columns are the **2020-2024 ACS 5-year estimates** from `https://api.census.gov/data/2024/acs/acs5`, at ZIP Code Tabulation Area level, pulled on 2026-10-15 by `scripts/pull_census.py`. The starter file this replaced was the 2018-2022 ACS 5-year: `pull_census.py --year 2022` reproduces it byte for byte. The two Zillow columns were not refreshed and still come from the starter file.

Five ZIPs in `miami_dade_zctas.txt` (33090, 33111, 33114, 33116, 33124) have no row: they are PO-box-only ZIPs with no ZCTA, so the Census publishes nothing for them.

In this vintage, median home value (`B25077_001E`) is suppressed for Downtown (33128), one of the anchor ZIPs, and `clean_data.py` imputes it. It was measured ($292,400) in the 2018-2022 file.

| Column | Type | Description |
|--------|------|-------------|
| NAME | string | Census ZCTA label |
| B01003_001E | int | Total population (ACS) |
| B25064_001E | int | Median gross rent (ACS); `-666666666` = missing/suppressed; `3501` is a top-code meaning "$3,500 or more", not a measurement (33149 and 33158 in this vintage) |
| B25077_001E | int | Median home value (ACS); `2000001` is a top-code meaning "$2,000,000 or more", not a measurement |
| B07003_001E | int | Total population 1 year and over (migration universe) |
| B07003_004E | int | Same house 1 year ago |
| B07003_008E | int | Moved within same county, **male only** (the Census label is "Total: Moved within same county: Male"; the total is `B07003_007E`, which this file does not include) |
| B07003_010E | int | Moved from different county within same state |
| B11016_001E | int | Total households |
| B25003_002E | int | Owner-occupied units |
| B25003_003E | int | Renter-occupied units |
| zip | string | 5-digit ZIP code |
| moved_different_house_pct | float | Share who moved to a different house (derived) |
| median_rent_usd | int | Median rent (ACS or derived) |
| population | int | Population count |
| zillow_home_value_index | float | Zillow Research-style home value index |
| zillow_rent_index | float | Zillow Research-style rent index |

## miami_dade_zctas.txt

Plain-text list of Miami-Dade ZIP codes used to scope the project.

## area_features.csv

**Blended starter file** for the recommender. Joins public rent/migration fields with normalized preference proxies (transit, social, quiet, pet-friendly, walkable). Some `area_name` labels are illustrative neighborhood names.

| Column | Type | Description |
|--------|------|-------------|
| zip | string | Miami ZIP code |
| area_name | string | Neighborhood name, Census place name, or ZCTA label. ZIPs that had only a ZCTA label were named from the Census 2020 ZCTA-to-place relationship file by `scripts/add_area_names.py` ("Hialeah", or "Homestead area" when the place covers 20-40% of the ZIP's land). 9 ZIPs with no clear main place keep the ZCTA label, so the agent calls them by ZIP. |
| rent_band | string | Illustrative rent range bucket |
| transit | float 0-1 | Transit access proxy |
| social | float 0-1 | Social activity proxy |
| quiet | float 0-1 | Quiet environment proxy |
| pet_friendly | float 0-1 | Pet-friendly proxy |
| walkable | float 0-1 | Walkability proxy |
| migration_score | float 0-1 | In-migration activity proxy (derived) |
| median_rent_usd | int | ACS median gross rent, copied from `miami_dade_public_features.csv` by `pull_census.py --sync-area-rent` |
| co_living_friendly | float 0-1 | How suitable the ZIP is for co-living (only used when user selects co_living) |

**Primary demo ZIPs:** Wynwood `33127`, Downtown `33128`, Brickell `33130`.

## area_options.csv

**Synthetic** demo cards. **NOT REAL LISTINGS.**

| Column | Type | Description |
|--------|------|-------------|
| option_id | string | Synthetic ID (SYN-*) |
| zip | string | Join key to area_features |
| rent_band | string | Illustrative band |
| housing_preference | string | `own_apartment` or `co_living` |
| household | string | `alone` or `with_co_leaser` (someone on the same private lease — not co-living) |
| tags | string | Comma-separated preference tags |
| summary | string | Short description (e.g. couple + own apartment in Wynwood) |
| disclaimer | string | Must display NOT A REAL LISTING |

## crowd_text_snippets.csv

**Real review text (Task #13)** for the three anchor ZIPs (33127, 33128, 33130): 78 word-for-word excerpts of Google Maps reviews from [Google Local Data (2021)](https://mcauleylab.ucsd.edu/public_datasets/gdrive/googlelocal/), UCSD McAuley Lab. Only sentences about the area (transit, walking, noise, nightlife, pets) were kept, not sentences about one business or building. Reviewer names and IDs were removed, and sentences that describe an area as unsafe or by who lives there were left out. Curly quotes were changed to plain ones. Reviews date from 2013 to 2021.

5 snippets come from reviews originally in another language. They use the English translation Google provided in the dataset, so they are the translation's words, not the reviewer's. Their `source` is `google_local_2021_translated` so they can be filtered out.

How it was built: `scripts/build_crowd_text.py` filters the Florida review files to businesses in the three anchor ZIPs, then writes this CSV from `crowd_text_selection.json`, the list of hand-picked excerpts (each with the Google business ID it came from).

- To change or remove a snippet, edit `crowd_text_selection.json` and run `python -m scripts.build_crowd_text build`. No download needed.
- To check every excerpt against the original reviews, or to add more ZIPs, download the Florida files from the link above, run `filter`, then `build --check`. Steps are at the top of the script.

Downtown (33128) is thin: the dataset has few reviews there that talk about the area, so it has 2 `social`, 2 `quiet` and no `pet_friendly` snippets. `crowd_themes('33128', 'pet_friendly')` returns `no_snippets`.

Dataset citation: Li, Shang, McAuley, *UCTopic*, ACL 2022; Yan, He, Li, Zhang, McAuley, *Personalized Showcases*, SIGIR 2023.

Terms of use: the dataset page asks users to cite the papers above and states no other license. The review text is user-written Google Maps content. This public repo includes only a small set of short excerpts (3 ZIPs) for a non-commercial student project, with the source cited. The full dataset is available from the [UCSD dataset page](https://mcauleylab.ucsd.edu/public_datasets/gdrive/googlelocal/).

| Column | Type | Description |
|--------|------|-------------|
| snippet_id | string | Stable ID set in `crowd_text_selection.json`; it does not change when other snippets are added or removed, and removed IDs are not reused |
| zip | string | Associated ZIP |
| source | string | `google_local_2021`, or `google_local_2021_translated` for Google-translated reviews (see above) |
| theme | string | One of `transit`, `walkable`, `social`, `quiet`, `pet_friendly` |
| text | string | Snippet text (aggregate use only) |

## Limitations

- Snapshot data only — not live market feeds.
- Census suppression codes must be handled explicitly in preprocessing.
- Synthetic options are for UI demonstration; never present them as real listings.
- Do not use outputs for leasing decisions or demographic steering.
- English-only text bias may apply when using real review corpora.

## Rent reference ranges — Task #12

Sources:
- Census ACS 2020–2024 five-year median gross rent (B25064_001E).
- Zillow Research ZIP-level smoothed ZORI, all homes plus multifamily,
  September 2026 observation, downloaded October 29, 2026.
  https://files.zillowstatic.com/research/public_csvs/zori/Zip_zori_uc_sfrcondomfr_sm_month.csv

Units: USD/month.

When both estimates are usable:
- rent_lower_usd = min(ACS, ZORI)
- rent_upper_usd = max(ACS, ZORI)

A ZIP qualifies when budget_max >= rent_lower_usd.
Budgets above the upper estimate remain eligible.
Results identify whether the budget is within the reference range
or above the upper estimate. Rent does not affect cosine similarity.

Suppressed, originally missing, imputed, nonpositive, nonfinite,
and top-coded ACS rents are not used as exact estimates.
Unavailable Zillow rents are not imputed.
If only one source is usable, both numeric bounds equal that estimate
and rent_basis identifies the single source.
If neither source is usable, the ZIP is excluded.

Zillow coverage is 75/80 project ZIPs. Missing Zillow values do not
exclude a ZIP when a usable ACS estimate exists.

These are reference estimates from different measures and periods,
not guaranteed market minimum/maximum rents or available listings.
They are not co-living room prices or per-person rents.
Household selection does not divide rent.

Recommendation results include both bounds, usable source values,
source periods, rent_basis, budget_position, and a disclaimer.
budget_rent_usd is the lower estimate used for eligibility.

Validation: recommender self-check and 22 evaluation tests passed.
On the current 20 profiles: Precision@3 = 0.317,
Precision@5 = 0.200, mean cosine = 0.8081,
budget filter pass rate = 100%.

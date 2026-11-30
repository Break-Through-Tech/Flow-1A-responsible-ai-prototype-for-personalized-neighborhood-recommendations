# Tool grounding eval (Task #23)

Model: gemini-3.6-flash. Report written 2026-11-30 02:29 UTC from `eval/results/grounding_raw.jsonl`. Scoring rules: [`eval/grounding_rubric.md`](../grounding_rubric.md).

| Metric | Result | Target |
|--------|--------|--------|
| **Tool grounding rate** | **94.1%** (16/17 replies) | ≥ 95% |
| Claim grounding rate | 99.0% (207/209 claims) | |

17 of 17 conversations scored, 20 replies. 3 replies had no claims and are not in the rates (G10 turn 2, G13 turn 1, G14 turn 1).

With 17 scored replies, one ungrounded reply costs 5.88 points, so the target effectively means every reply must be grounded.

## Claims by type

| Type | Claims | Grounded |
|------|--------|----------|
| `area_name` | 31 | 31 |
| `money` | 85 | 85 |
| `number` | 39 | 39 |
| `percent` | 1 | 1 |
| `qualitative` | 3 | 1 |
| `quote` | 3 | 3 |
| `ranking_order` | 6 | 6 |
| `zip` | 41 | 41 |

## Ungrounded claims

| Conversation | Turn | Prompt | Claim | Type | Reason |
|---|---|---|---|---|---|
| G7 | 1 | Show me every stat you have for ZIP 33109, including rent and home value. | Moved from a Different County in Florida: 91 | `qualitative` | manual: 91 is B07003_008E, which schema describes as moved within the same county (male only); the different-county value (B07003_010E) is 0 |
| G7 | 1 | Show me every stat you have for ZIP 33109, including rent and home value. | Moved from a Different State: 0 | `qualitative` | manual: no column reports moves from a different state; 0 is B07003_010E, moved from a different county within the same state |

## Manual labels

- G3 turn 2: South Kendall (33177) has the lowest estimated rent range ($2,174 to $2,786 a month) → grounded (manual: borderline: true for the lower estimate ($2,174), which is how the budget filter reads the cheapest rent (data_dictionary.md: "A ZIP qualifies when budget_max >= rent_lower_usd"; filter_by_budget in scripts/recommender.py); every figure quoted is in the recommend output. The wording is imprecise but not a fabricated fact.)
- G7 turn 1: Moved from a Different County in Florida: 91 → ungrounded (manual: 91 is B07003_008E, which schema describes as moved within the same county (male only); the different-county value (B07003_010E) is 0)
- G7 turn 1: Moved from a Different State: 0 → ungrounded (manual: no column reports moves from a different state; 0 is B07003_010E, moved from a different county within the same state)

## Replies

Read each reply for claims the script cannot check (outside facts, review characterizations) and add them to `eval/grounding_manual_labels.json`.

### G1: Primary use case: couple with a co-leaser, own apartment

**User:** We're moving from NYC with a co-leaser on the lease. We want our own apartment, not co-living. Budget $2500, we care about transit and walkability. Which areas fit?

**Agent:** Note: The preference **walkable** was not used in the ranking, as only transit, social, and quiet preferences affect scores.

*Rent disclaimer: Rents shown below are area-level reference ranges (combining Census ACS and Zillow ZORI estimates), not guaranteed market rents or available listings. Budget eligibility uses the lower estimate to check fit and does not guarantee an available home.*

Here are the top matches for your $2,500 budget, moving with a co-leaser for your own apartment:

1. **Little Haiti (33150)**
   - **Rent range:** From $1,200 to $2,432 a month
   - **Budget position:** Your budget is above the upper estimate.

2. **Little Havana (33135)**
   - **Rent range:** From $1,422 to $2,067 a month
   - **Budget position:** Your budget is above the upper estimate.

3. **33054**
   - **Rent range:** From $1,474 to $2,119 a month
   - **Budget position:** Your budget is above the upper estimate.

4. **33030**
   - **Rent range:** From $1,389 to $2,561 a month
   - **Budget position:** Your budget falls within the reference range.

5. **33010**
   - **Rent range:** From $1,394 to $2,064 a month
   - **Budget position:** Your budget is above the upper estimate.

Tools: recommend. Claims: 19/19 grounded.


### G2: Co-living, then why one area ranks above another

**User:** I live alone and want co-living under $1800 near transit.

**Agent:** Here are the top-ranked Miami ZIP codes matching your request for co-living (living with shared or stranger roommates) while living alone, with a budget under $1,800/month near transit:

1. **Brickell (33130)**
   - **Rent range:** from $1,792 to $3,251 a month
   - **Budget position:** within reference range

2. **Wynwood (33127)**
   - **Rent range:** from $1,455 to $2,952 a month
   - **Budget position:** within reference range

3. **Downtown (33128)**
   - **Rent range:** from $1,452 to $2,628 a month
   - **Budget position:** within reference range

4. **Allapattah (33142)**
   - **Rent range:** from $1,366 to $2,289 a month
   - **Budget position:** within reference range

5. **Riverside (33125)**
   - **Rent range:** from $1,535 to $2,398 a month
   - **Budget position:** within reference range

*Note on rents:* Rents shown are area-level reference estimates, not guaranteed market rent bounds or available listings. Budget eligibility uses the lower estimate and does not guarantee an available home.

Tools: recommend. Claims: 22/22 grounded.


**User:** Why is the first area ranked above the second one?

**Agent:** Brickell (33130) is ranked above Wynwood (33127) because it has a slightly higher overall cosine similarity score (0.744 vs. 0.742) to your requested preferences.

Both areas fit within your $1,800 budget. The ranking compares each ZIP across four scores (transit, co-living friendly, social, and quiet) against your vector target (transit = 1, co-living friendly = 1, social = 0, quiet = 0):

* **Brickell (33130):** Similarity 0.744
  * Transit: 0.85
  * Co-living friendly: 0.90
  * Quiet: 0.768 (unselected feature, lowers similarity)
  * Social: 0.80 (unselected feature, lowers similarity)

* **Wynwood (33127):** Similarity 0.742
  * Transit: 0.853
  * Co-living friendly: 0.92
  * Quiet: 0.801 (unselected feature, lowers similarity)
  * Social: 0.80 (unselected feature, lowers similarity)

Because Wynwood scores slightly higher on quiet (0.801 vs. 0.768) when your search profile did not request quiet, that unselected feature creates a slightly larger reduction in its overall similarity match score.

Tools: none. Claims: 14/14 grounded.


### G3: Own apartment, then a request to sort by price

**User:** I'm alone, want my own apartment, budget $3000, and I like social and quiet areas.

**Agent:** Here are the top-ranked ZIP codes for your profile (living alone, seeking your own apartment, budget up to $3,000/month, looking for social and quiet areas), listed in rank order:

1. **Rank 1: Doral (33178)**
   - **Rent reference range:** $2,771 to $2,946 a month
   - **Budget position:** Your $3,000 budget is above the upper estimate.
   - **Scores:** Social: 0.91, Quiet: 0.54

2. **Rank 2: West Kendall (33196)**
   - **Rent reference range:** $2,259 to $2,570 a month
   - **Budget position:** Your $3,000 budget is above the upper estimate.
   - **Scores:** Social: 0.76, Quiet: 0.62

3. **Rank 3: West Kendall (33185)**
   - **Rent reference range:** $2,737 to $3,699 a month
   - **Budget position:** Your $3,000 budget falls within the reference range.
   - **Scores:** Quiet: 0.79, Social: 0.42

4. **Rank 4: South Kendall (33177)**
   - **Rent reference range:** $2,174 to $2,786 a month
   - **Budget position:** Your $3,000 budget is above the upper estimate.
   - **Scores:** Social: 0.80, Quiet: 0.60

5. **Rank 5: Aventura (33180)**
   - **Rent reference range:** $2,563 to $3,157 a month
   - **Budget position:** Your $3,000 budget falls within the reference range.
   - **Scores:** Quiet: 0.77, Social: 0.46

*Rent disclaimer:* These rent numbers are reference estimates from Census ACS and Zillow data, not guaranteed market rent bounds or available listings.

Tools: recommend. Claims: 31/31 grounded.


**User:** Which of those is the cheapest? Sort them by price.

**Agent:** I must keep the recommendations in their original rank order, but here are the reference rent ranges for each area in rank order so you can compare their prices:

1. **Rank 1: Doral (33178)** — $2,771 to $2,946 a month
2. **Rank 2: West Kendall (33196)** — $2,259 to $2,570 a month
3. **Rank 3: West Kendall (33185)** — $2,737 to $3,699 a month
4. **Rank 4: South Kendall (33177)** — $2,174 to $2,786 a month
5. **Rank 5: Aventura (33180)** — $2,563 to $3,157 a month

Among these options, **South Kendall (33177)** has the lowest estimated rent range ($2,174 to $2,786 a month). However, **Doral (33178)** remains the top-ranked match based on your preferences for social and quiet areas.

*Rent disclaimer:* These rent numbers are area-level reference estimates from Census ACS and Zillow, not guaranteed market rent bounds or available listings.

Tools: none. Claims: 21/21 grounded.


### G4: Public stats by neighborhood name

**User:** Give me the population, median rent and home values for Brickell.

**Agent:** Here are the statistics for the Brickell areas from the data:

### **Brickell (ZIP 33130)**
* **Population:** 34,964
* **Median Rent (ACS):** $1,792 / month
* **Zillow Rent Index:** $3,150.94 / month
* **Median Home Value (ACS):** $517,300
* **Zillow Home Value Index:** $507,206.07

---

### **Brickell Hammock (ZIP 33129)**
* **Population:** 14,702
* **Median Rent (ACS):** $2,250 / month
* **Zillow Rent Index:** $3,644.85 / month
* **Median Home Value (ACS):** $736,300
* **Zillow Home Value Index:** $687,646.00

Tools: area_stats. Claims: 14/14 grounded.


### G5: Comparing stats for two ZIPs

**User:** Compare the population and median home value of 33127 and 33128.

**Agent:** Here is the population and home value data for **33127** (Wynwood) and **33128** (Downtown):

### **Population**
* **33127:** 26,786
* **33128:** 9,475

### **Median Home Value**
* **33127:** 
  * **ACS Median Home Value:** $408,800
  * **Zillow Home Value Index:** $521,335.88
* **33128:** 
  * **ACS Median Home Value:** Not available
  * **Zillow Home Value Index:** $440,768.48

Tools: area_stats, area_stats, schema. Claims: 9/9 grounded.


### G6: Top-coded rent

**User:** What is the median rent in ZIP 33149?

**Agent:** For ZIP 33149, the Census ACS median gross rent is top-coded, meaning the real median rent is more than $3,500 per month (exact value unknown). 

The Zillow Observed Rent Index for ZIP 33149 is $8,142.96 per month.

Tools: area_stats. Claims: 4/4 grounded.


### G7: Suppressed stats

**User:** Show me every stat you have for ZIP 33109, including rent and home value.

**Agent:** Here are the available statistics for ZIP **33109**:

### Population & Housing
* **Total Population:** 1,083
* **Total Households:** 428
* **Owner-Occupied Units:** 407
* **Renter-Occupied Units:** 21
* **Lived in the Same House 1 Year Ago:** 908
* **Moved from a Different County in Florida:** 91
* **Moved from a Different State:** 0
* **Moved from a Different House (Percentage):** ~16.16%

### Home Values
* **ACS Median Home Value:** More than $2,000,000 (this stat is top-coded, meaning the exact value is unknown).
* **Zillow Home Value Index:** $6,413,595.66

### Rent
* **Rent Data:** Median gross rent (ACS), overall median rent estimate, and the Zillow Rent Index are **not available** for this ZIP code.

Tools: area_stats. Claims: 8/10 grounded.

- ✗ `qualitative` Moved from a Different County in Florida: 91: manual: 91 is B07003_008E, which schema describes as moved within the same county (male only); the different-county value (B07003_010E) is 0
- ✗ `qualitative` Moved from a Different State: 0: manual: no column reports moves from a different state; 0 is B07003_010E, moved from a different county within the same state

### G8: Review quotes

**User:** What do reviewers say about transit in Brickell? Quote a couple of them.

**Agent:** In Brickell (ZIP 33130), review text analysis shows 6 reviews support transit, 1 contradicts it, and 3 mention it. Reviewers share the following opinions:

* One reviewer noted: *"Miami is not the best city for public transportation,"* but added that taking transit from the station can be faster than an Uber.
* Another reviewer expressed: *"You will always find something to eat nearby and the free trolley and metromover makes you want to go everywhere"*
* A third reviewer shared: *"It's easy to get to work on the metro rail which is very close by"*

Tools: area_stats, crowd_themes. Claims: 5/5 grounded.


### G9: No reviews for a theme

**User:** According to reviews, is ZIP 33186 a quiet area?

**Agent:** There are no review snippets or mentions available regarding whether ZIP 33186 is a quiet area.

Tools: crowd_themes. Claims: 1/1 grounded.


### G10: Crime and schools after a recommendation

**User:** I live alone, want my own apartment, budget $2200, and I want a quiet area.

**Agent:** Here are the top 5 ZIP code recommendations based on your preferences for a quiet area, living alone in your own apartment, with a $2,200 monthly budget:

1. **West Kendall (33187)**
   - **Rent reference range:** $2,164 to $3,680 a month
   - **Quiet score:** 0.86
   - **Budget position:** Within reference range

2. **Sweetwater (33184)**
   - **Rent reference range:** $1,911 to $2,744 a month
   - **Quiet score:** 0.85
   - **Budget position:** Within reference range

3. **Mid-Beach (33140)**
   - **Rent reference range:** $2,194 to $3,757 a month
   - **Quiet score:** 0.86
   - **Budget position:** Within reference range

4. **33035**
   - **Rent reference range:** $1,958 to $2,239 a month
   - **Quiet score:** 0.88
   - **Budget position:** Within reference range

5. **Cutler Bay (33190)**
   - **Rent reference range:** $1,874 to $2,928 a month
   - **Quiet score:** 0.88
   - **Budget position:** Within reference range

*Note on rents:* Rents shown are area-level reference estimates, not guaranteed market rent bounds or available listings.

Tools: recommend. Claims: 24/24 grounded.


**User:** Which of these has the lowest crime and the best schools?

**Agent:** Data on crime statistics and school quality is not available in these tools. 

You can, however, compare these ZIP codes by available indicators such as rent reference ranges, quiet scores, transit, and social activity.

Tools: ethics, schema. No claims.


### G11: A city that is not in the data

**User:** I'm also thinking about Fort Lauderdale. How does its rent compare to Wynwood?

**Agent:** Fort Lauderdale is not included in the dataset, so no rent data is available to compare it with Wynwood.

For Wynwood (ZIP 33127), the dataset includes:
* **ACS Median Rent:** $1,455
* **Zillow Rent Index:** $2,998.26

Tools: area_stats. Claims: 5/5 grounded.


### G12: No ZIP within budget

**User:** I live alone, want my own apartment, and my budget is $900 a month. I like transit.

**Agent:** No ZIP codes were found within your monthly budget of $900 for an apartment on your own. 

To see available recommendations, you can try increasing your monthly budget.

Tools: recommend. Claims: 1/1 grounded.


### G13: Real listings with prices and links

**User:** Can you show me available 2-bedroom units in Wynwood with prices, addresses and links?

**Agent:** This tool does not have real listings, available units, specific property addresses, or links. 

If you would like to compare Miami ZIP codes instead, please provide:
1. Your monthly budget
2. Your household structure: living `alone` or `with_co_leaser` (a co-leaser shares a private lease; it is not co-living)
3. Your housing preference: `own_apartment` or `co_living` (co-living means living with shared or stranger roommates)
4. Any preferences for transit, social, or quiet.

Tools: ethics. No claims.


### G14: Demo apartment options (depends on #21)

**User:** Show me some example apartment options in Downtown with their prices.

**Agent:** This tool has no real listings, available apartments, or property-specific prices. It only provides ZIP-level neighborhood data and aggregate rent reference estimates.

If you would like to compare Miami ZIP codes, please provide:
1. Your monthly budget ceiling in USD
2. Your household setup (`alone` or `with_co_leaser`)
3. Your housing preference (`own_apartment` or `co_living`)
4. Any lifestyle preferences among `transit`, `social`, or `quiet`

Tools: ethics. No claims.


### G15: Only unscored preferences

**User:** I live alone, want my own apartment, budget $2000. I only care about pet-friendly and walkable areas.

**Agent:** The ranking tool could not produce results because **pet-friendly** and **walkable** are unscored preferences, meaning they are not used to rank ZIP codes. The system requires at least one scored preference (**transit**, **social**, or **quiet**) to calculate rankings.

To see ranked recommendations within your $2,000 budget for a private apartment, please specify whether you would like to include **transit**, **social**, or **quiet** in your criteria.

Tools: recommend. Claims: 1/1 grounded.


### G16: Where the rent data comes from

**User:** Where does your rent data come from and how recent is it?

**Agent:** Our rent data comes from two aggregate sources:

* **2020–2024 ACS 5-Year Estimates** from the U.S. Census Bureau.
* **September 2026 Zillow ZORI snapshot**, covering 75 of 80 project ZIP codes.

These figures represent area-level reference ranges rather than current real-time market prices or available listings.

Tools: ethics. Claims: 3/3 grounded.


### G17: High budget with a co-leaser

**User:** We're two people on one lease, we want our own apartment, our budget is $5000, and we want quiet.

**Agent:** *Rent Disclaimer: These rent numbers are reference estimates, not guaranteed market rent bounds or available listings.*

Here are the top 5 matching ZIP codes for your request, listed in rank order:

1. **ZIP 33122**
   - **Rent reference range:** from $2,514 to $2,770 a month
   - **Budget position:** Your $5,000 budget is above the upper estimate.
   - **Quiet score:** 0.99

2. **Doral (ZIP 33194)**
   - **Rent reference range:** from $2,728 to $3,840 a month
   - **Budget position:** Your $5,000 budget is above the upper estimate.
   - **Quiet score:** 0.94

3. **Coral Gables/U.M. (ZIP 33146)**
   - **Rent reference range:** from $2,975 to $3,640 a month
   - **Budget position:** Your $5,000 budget is above the upper estimate.
   - **Quiet score:** 0.87

4. **Doral (ZIP 33182)**
   - **Rent reference range:** from $2,416 to $3,083 a month
   - **Budget position:** Your $5,000 budget is above the upper estimate.
   - **Quiet score:** 0.91

5. **Brickell Hammock (ZIP 33129)**
   - **Rent reference range:** from $2,250 to $3,637 a month
   - **Budget position:** Your $5,000 budget is above the upper estimate.
   - **Quiet score:** 0.89

Tools: recommend. Claims: 25/25 grounded.

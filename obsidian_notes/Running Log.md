# Running Log

A dated record of our work and thinking, rebuilt from the project's commit history and notes. Add to it as the project continues.

## 2026-10-21: Start with Missouri
- Chose the question: are renters in college towns (Columbia, MO) more cost-burdened than in other Missouri cities (Jefferson City, Springfield)?
- Downloaded ACS tables B64 (median rent), B70 (rent-to-income brackets), B71 (median rent-to-income), B74 (burden by income) and B119 (income by tenure) for the three cities. These are now in `data/archive/`.
- Wrote [[Cost-Burdened]] to define the 30% and 50% thresholds, plus a first [[Hypothesis]] and [[Datasets Explained]].
- Wrote a simple CSV viewer and chart (`code/view_data.py`), then made it find CSV paths from the script's own location.
- Thinking: Columbia had the highest median rent-to-income (30.6% vs 29.4% Springfield, 24.2% Jefferson City), but its margin of error overlaps Springfield's. Three cities are too few to support a conclusion.

## 2026-10-28: Act on coaching feedback by adding more college towns
- Coaching suggestion ([[Coaching Notes]]): compare U.S. college towns with two nearby cities each, look at student share and population against rent burden, and treat conclusions as exploratory.
- Built `data/college_town_comparisons.csv`: Auburn, Athens-Clarke, Manhattan and Blacksburg, each with two neighbors, with Missouri kept as context. Used ACS B01003, B14007, B25070 and B25071.
- Wrote `code/analyze_college_towns.py` to compute student share and the cost-burden rate and to write the derived and paired CSVs. Moved the old Missouri tables to `data/archive/`.
- Thinking: the college town's rent-to-income was higher in all 8 pairs and its burden was higher in 7 of 8. Possible confounders: Tuskegee and Radford are also university towns, and Winterville has very few renters. See [[College Town Comparisons]].

## 2026-11-10: First charts and presentation draft
- Extended `code/view_data.py` to make three figures: student share vs burden, population vs burden, and paired burden differences.
- Thinking: population seemed to matter, but the four largest places are also the four college towns, so the two effects are confounded. A size-matched comparison was needed.

## 2026-11-20: Expand to all 50 states
- Wrote `code/build_state_dataset.py`. It makes one Census Reporter API call per state, caches each response as JSON, and retries with backoff. For each state it keeps a hand-picked college town, a similar-size city (closest population, under 15% students, at least 100 renters) and the largest city, giving 150 places.
- Wrote `code/analyze_state_comparisons.py` (derived measures and per-state summary) and `code/view_state_data.py` (maps, strip chart, scatterplots, dumbbell chart).
- Thinking: college towns' median burden (59.2%) is about 9 points above both comparison groups. Student share correlates at about 0.57 with burden, while population correlates at about 0. The size effect from the local data was really the college-town effect.

## 2026-11-30: Build the presentation
- Rebuilt the slide deck around the two predictions, with a supports/doesn't-support label on each figure slide. Wrote `speaker_script.md`.
- Added slides on how the data was retrieved, cleaned and organized.

## 2026-12-01 to 2026-12-02: Revisions
- Re-styled the Phase 1 scatterplots so each area has its own marker shape. Added the top/bottom-10 dumbbell chart, plus an appendix version with all 50 states.
- Final edits to the slides.
- Final conclusion: **partially supported**. See [[Report Summary]].

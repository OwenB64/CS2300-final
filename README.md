# CS2300 Final

## Contents

- `CS2300_Final_Presentation.pptx` — presentation with the hypothesis, ACS measures, scatterplots, paired comparisons, and exploratory conclusion
- `figures/` — three descriptive graphs for the coaching-note comparison
- `data/` — consolidated 2024 ACS five-year data for four college towns, eight comparison cities, and the original Missouri context; older Missouri source tables are retained in `data/archive/`
- `obsidian_notes/` — project notes, including the [college-town comparison](obsidian_notes/College%20Town%20Comparisons.md)
- `code/` — `analyze_college_towns.py` regenerates the derived CSVs; `view_data.py` saves three graphs in `figures/`
- 50-state expansion — `data/state_city_comparisons.csv` has 150 places (a college town, a similar-size city, and the largest city in every state) from the same 2024 ACS five-year tables via Census Reporter; `code/build_state_dataset.py` downloads and selects them, and `code/analyze_state_comparisons.py` writes `state_city_comparisons_derived.csv` and the per-state `state_city_pair_summary.csv`; `code/view_state_data.py` saves maps and charts in `figures/states/`

## Submission

- Notebook: `obsidian_notes/`. Start with [Report Summary](obsidian_notes/Report%20Summary.md) (formal summary, with links to the code and data files) and [Running Log](obsidian_notes/Running%20Log.md) (dated log of the work and our thinking).
- Large raw downloads (`data/census_reporter_cache/`, about 40 MB, and `data/map_cache/`) are not submitted; short excerpts are in `data/raw_samples/`.
- Build the Canvas zip with `python code/make_submission.py`, which writes `CS2300_Final_Submission.zip`.

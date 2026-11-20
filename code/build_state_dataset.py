"""Build a 50-state, 150-city dataset from Census Reporter.

For every state this script keeps three places:

1. college_town      - a chosen college town (listed in COLLEGE_TOWNS below)
2. similar_size_city - the place in the same state whose population is closest
                       to the college town's, skipping other college towns
3. largest_city      - the most populous place in the state

The data are the same 2024 ACS five-year estimates (2020-2024) used in
data/college_town_comparisons.csv, downloaded from the Census Reporter API
(https://censusreporter.org), tables B01003, B14007, B25070, and B25071.
The output columns match data/college_town_comparisons.csv.

Run:  python code/build_state_dataset.py
Then: python code/analyze_state_comparisons.py
"""

import json
import time
import urllib.request
from pathlib import Path

import pandas as pd

DATA_FOLDER = Path(__file__).resolve().parent.parent / "data"
OUTPUT_FILE = DATA_FOLDER / "state_city_comparisons.csv"
CACHE_FOLDER = DATA_FOLDER / "census_reporter_cache"

RELEASE = "acs2024_5yr"
TABLES = "B01003,B14007,B25070,B25071"
API_URL = "https://api.censusreporter.org/1.0/data/show/{release}?table_ids={tables}&geo_ids=160|04000US{fips}"

# A nearby-size city must have a resident student share below this value,
# so it is not just another college town.
MAX_COMPARISON_STUDENT_SHARE = 15.0
# Skip places with too few renters for a stable rent-burden rate.
MIN_COMPARISON_RENTERS = 100

# state abbreviation: (state FIPS, state name, Census Reporter place name, university)
COLLEGE_TOWNS = {
    "AL": ("01", "Alabama", "Auburn, AL", "Auburn University"),
    "AK": ("02", "Alaska", "College, AK", "University of Alaska Fairbanks"),
    "AZ": ("04", "Arizona", "Flagstaff, AZ", "Northern Arizona University"),
    "AR": ("05", "Arkansas", "Fayetteville, AR", "University of Arkansas"),
    "CA": ("06", "California", "Davis, CA", "University of California, Davis"),
    "CO": ("08", "Colorado", "Boulder, CO", "University of Colorado Boulder"),
    "CT": ("09", "Connecticut", "Storrs, CT", "University of Connecticut"),
    "DE": ("10", "Delaware", "Newark, DE", "University of Delaware"),
    "FL": ("12", "Florida", "Gainesville, FL", "University of Florida"),
    "GA": ("13", "Georgia", "Athens-Clarke County unified government (balance), GA", "University of Georgia"),
    "HI": ("15", "Hawaii", "Hilo, HI", "University of Hawaii at Hilo"),
    "ID": ("16", "Idaho", "Rexburg, ID", "Brigham Young University-Idaho"),
    "IL": ("17", "Illinois", "Champaign, IL", "University of Illinois Urbana-Champaign"),
    "IN": ("18", "Indiana", "Bloomington, IN", "Indiana University Bloomington"),
    "IA": ("19", "Iowa", "Ames, IA", "Iowa State University"),
    "KS": ("20", "Kansas", "Manhattan, KS", "Kansas State University"),
    "KY": ("21", "Kentucky", "Richmond, KY", "Eastern Kentucky University"),
    "LA": ("22", "Louisiana", "Ruston, LA", "Louisiana Tech University"),
    "ME": ("23", "Maine", "Orono, ME", "University of Maine"),
    "MD": ("24", "Maryland", "College Park, MD", "University of Maryland"),
    "MA": ("25", "Massachusetts", "Amherst Town, MA", "University of Massachusetts Amherst"),
    "MI": ("26", "Michigan", "Ann Arbor, MI", "University of Michigan"),
    "MN": ("27", "Minnesota", "Mankato, MN", "Minnesota State University, Mankato"),
    "MS": ("28", "Mississippi", "Starkville, MS", "Mississippi State University"),
    "MO": ("29", "Missouri", "Columbia, MO", "University of Missouri"),
    "MT": ("30", "Montana", "Bozeman, MT", "Montana State University"),
    "NE": ("31", "Nebraska", "Kearney, NE", "University of Nebraska at Kearney"),
    "NV": ("32", "Nevada", "Reno, NV", "University of Nevada, Reno"),
    "NH": ("33", "New Hampshire", "Durham, NH", "University of New Hampshire"),
    "NJ": ("34", "New Jersey", "New Brunswick, NJ", "Rutgers University-New Brunswick"),
    "NM": ("35", "New Mexico", "Las Cruces, NM", "New Mexico State University"),
    "NY": ("36", "New York", "Ithaca, NY", "Cornell University and Ithaca College"),
    "NC": ("37", "North Carolina", "Chapel Hill, NC", "University of North Carolina at Chapel Hill"),
    "ND": ("38", "North Dakota", "Grand Forks, ND", "University of North Dakota"),
    "OH": ("39", "Ohio", "Athens, OH", "Ohio University"),
    "OK": ("40", "Oklahoma", "Stillwater, OK", "Oklahoma State University"),
    "OR": ("41", "Oregon", "Corvallis, OR", "Oregon State University"),
    "PA": ("42", "Pennsylvania", "State College, PA", "Penn State University Park"),
    "RI": ("44", "Rhode Island", "Kingston, RI", "University of Rhode Island"),
    "SC": ("45", "South Carolina", "Clemson, SC", "Clemson University"),
    "SD": ("46", "South Dakota", "Brookings, SD", "South Dakota State University"),
    "TN": ("47", "Tennessee", "Cookeville, TN", "Tennessee Technological University"),
    "TX": ("48", "Texas", "College Station, TX", "Texas A&M University"),
    "UT": ("49", "Utah", "Provo, UT", "Brigham Young University"),
    "VT": ("50", "Vermont", "Middlebury, VT", "Middlebury College"),
    "VA": ("51", "Virginia", "Blacksburg, VA", "Virginia Tech"),
    "WA": ("53", "Washington", "Pullman, WA", "Washington State University"),
    "WV": ("54", "West Virginia", "Morgantown, WV", "West Virginia University"),
    "WI": ("55", "Wisconsin", "La Crosse, WI", "University of Wisconsin-La Crosse"),
    "WY": ("56", "Wyoming", "Laramie, WY", "University of Wyoming"),
}

# output column: (ACS table, ACS column)
COLUMNS = {
    "population": ("B01003", "B01003001"),
    "college_undergrad_residents": ("B14007", "B14007017"),
    "graduate_professional_residents": ("B14007", "B14007018"),
    "median_gross_rent_income_pct": ("B25071", "B25071001"),
    "renter_households_paying_cash_rent": ("B25070", "B25070001"),
    "rent_burden_30_34_9": ("B25070", "B25070007"),
    "rent_burden_35_39_9": ("B25070", "B25070008"),
    "rent_burden_40_49_9": ("B25070", "B25070009"),
    "rent_burden_50_plus": ("B25070", "B25070010"),
    "rent_not_computed": ("B25070", "B25070011"),
}

# A few margin-of-error columns use shorter names in the original CSV.
MOE_NAMES = {
    "college_undergrad_residents": "college_undergrad_moe",
    "graduate_professional_residents": "graduate_professional_moe",
    "renter_households_paying_cash_rent": "renter_households_moe",
}


def download_state(fips: str) -> dict:
    """Download all places (summary level 160) in one state.

    Each response is saved in data/census_reporter_cache/ (ignored by git),
    so later runs reuse it instead of asking Census Reporter again.
    """
    CACHE_FOLDER.mkdir(exist_ok=True)
    cache_file = CACHE_FOLDER / f"{RELEASE}_{fips}.json"
    if cache_file.is_file():
        return json.loads(cache_file.read_text())

    url = API_URL.format(release=RELEASE, tables=TABLES, fips=fips)
    request = urllib.request.Request(url, headers={"User-Agent": "cs2300-class-project"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                text = response.read().decode()
            break
        except OSError:
            if attempt == 4:
                raise
            time.sleep(15 * (attempt + 1))  # wait longer if the API is busy
    cache_file.write_text(text)
    time.sleep(2)  # be polite to the API between states
    return json.loads(text)


def state_places(response: dict) -> pd.DataFrame:
    """Turn one API response into a table with one row per place."""
    rows = []
    for geo_id, tables in response["data"].items():
        row = {"geography_id": geo_id, "name": response["geography"][geo_id]["name"]}
        for column, (table, code) in COLUMNS.items():
            row[column] = tables[table]["estimate"].get(code)
            row[MOE_NAMES.get(column, column + "_moe")] = tables[table]["error"].get(code)
        rows.append(row)
    places = pd.DataFrame(rows)
    students = places["college_undergrad_residents"] + places["graduate_professional_residents"]
    places["student_share"] = 100 * students / places["population"]
    places["computed_renters"] = places["renter_households_paying_cash_rent"] - places["rent_not_computed"]
    return places


def main() -> None:
    chosen = []
    for abbreviation, (fips, state, town_name, university) in COLLEGE_TOWNS.items():
        print(f"Downloading {state}...")
        places = state_places(download_state(fips))
        places = places.loc[places["population"] > 0]

        town = places.loc[places["name"] == town_name]
        if len(town) != 1:
            raise ValueError(f"Could not find {town_name} in the {state} download.")
        town = town.iloc[0]

        largest = places.sort_values("population", ascending=False).iloc[0]
        if largest["geography_id"] == town["geography_id"]:
            raise ValueError(f"{town_name} is the largest city in {state}; choose another college town.")

        candidates = places.loc[
            (~places["geography_id"].isin([town["geography_id"], largest["geography_id"]]))
            & (places["student_share"] < MAX_COMPARISON_STUDENT_SHARE)
            & (places["computed_renters"] >= MIN_COMPARISON_RENTERS)
            & places["median_gross_rent_income_pct"].notna()
        ]
        gap = (candidates["population"] - town["population"]).abs()
        similar = candidates.loc[gap.idxmin()]

        picks = [
            (town, "college_town", 0, f"{university}"),
            (similar, "similar_size_city", 1, f"Closest {state} population to {town_name.split(',')[0]} among places under {MAX_COMPARISON_STUDENT_SHARE:.0f}% resident students"),
            (largest, "largest_city", 2, f"Most populous place in {state}"),
        ]
        for place, role, number, context in picks:
            row = {
                "city": place["name"].rsplit(", ", 1)[0],
                "state": state,
                "geography_id": place["geography_id"],
                "role": role,
                "pair": state,
                "local_context": context,
            }
            for column in COLUMNS:
                row[column] = place[column]
                moe = MOE_NAMES.get(column, column + "_moe")
                row[moe] = place[moe]
            row["comparison_number"] = number
            chosen.append(row)

    old_columns = pd.read_csv(DATA_FOLDER / "college_town_comparisons.csv", nrows=0).columns
    output = pd.DataFrame(chosen)[list(old_columns)]
    output.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved {len(output)} rows to {OUTPUT_FILE.relative_to(DATA_FOLDER.parent)}")


if __name__ == "__main__":
    main()

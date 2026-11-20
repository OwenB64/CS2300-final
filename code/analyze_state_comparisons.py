from pathlib import Path

import pandas as pd

# Find the data folder next to this script's project folder.
data_folder = Path(__file__).resolve().parent.parent / "data"
data = pd.read_csv(data_folder / "state_city_comparisons.csv")

# Resident student share, calculated the same way as analyze_college_towns.py.
data["college_enrolled_residents_estimate"] = (
    data["college_undergrad_residents"] + data["graduate_professional_residents"]
)
data["college_resident_share_pct"] = (
    100 * data["college_enrolled_residents_estimate"] / data["population"]
).round(2)

# Calculate the renter cost-burden rate.
burden_columns = [
    "rent_burden_30_34_9",
    "rent_burden_35_39_9",
    "rent_burden_40_49_9",
    "rent_burden_50_plus",
]
data["rent_burdened_renter_estimate"] = data[burden_columns].sum(axis=1)
data["renter_households_with_computed_ratio"] = (
    data["renter_households_paying_cash_rent"] - data["rent_not_computed"]
)
data["rent_cost_burdened_share_pct"] = (
    100 * data["rent_burdened_renter_estimate"]
    / data["renter_households_with_computed_ratio"]
).round(2)
data.to_csv(data_folder / "state_city_comparisons_derived.csv", index=False)

# Put each state's three cities on one row.
measures = {
    "college_resident_share_pct": "student_share_pct",
    "population": "population",
    "median_gross_rent_income_pct": "median_rent_income_pct",
    "rent_cost_burdened_share_pct": "cost_burdened_pct",
}
summary = data[["state"]].drop_duplicates().reset_index(drop=True)
for role, prefix in [("college_town", "town"), ("similar_size_city", "similar"), ("largest_city", "largest")]:
    part = data.loc[data["role"] == role, ["state", "city", *measures]]
    part = part.rename(columns={"city": f"{prefix}_city", **{k: f"{prefix}_{v}" for k, v in measures.items()}})
    summary = summary.merge(part, on="state")

# College town minus each comparison city, in percentage points.
for other in ["similar", "largest"]:
    for measure in ["student_share_pct", "median_rent_income_pct", "cost_burdened_pct"]:
        summary[f"town_minus_{other}_{measure.removesuffix('_pct')}_pp"] = (
            summary[f"town_{measure}"] - summary[f"{other}_{measure}"]
        ).round(2)
summary.to_csv(data_folder / "state_city_pair_summary.csv", index=False)

# Print averages by role and how often the college town is higher.
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)
print("Averages by role (50 places each):")
print(
    data.groupby("role")[
        ["college_resident_share_pct", "median_gross_rent_income_pct", "rent_cost_burdened_share_pct"]
    ].mean().round(2).loc[["college_town", "similar_size_city", "largest_city"]]
)
for other, label in [("similar", "similar-size city"), ("largest", "largest city")]:
    print(f"\nStates where the college town is higher than its {label}:")
    for measure in ["student_share", "median_rent_income", "cost_burdened"]:
        column = summary[f"town_minus_{other}_{measure}_pp"]
        print(f"  {measure}: {(column > 0).sum()} of {column.notna().sum()}")

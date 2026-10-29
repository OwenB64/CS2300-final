from pathlib import Path

import pandas as pd

# Find the data folder next to this script's project folder.
data_folder = Path(__file__).resolve().parent.parent / "data"
data = pd.read_csv(data_folder / "college_town_comparisons.csv")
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
data.to_csv(data_folder / "college_town_comparisons_derived.csv", index=False)

# Make one table of college towns and one of nearby cities.
towns = data.loc[
    (data["role"] == "college_town") & (data["pair"] != "Missouri-context"),
    ["pair", "city", "college_resident_share_pct",
     "median_gross_rent_income_pct", "rent_cost_burdened_share_pct"],
].rename(columns={
    "city": "college_town",
    "college_resident_share_pct": "town_student_share_pct",
    "median_gross_rent_income_pct": "town_median_rent_income_pct",
    "rent_cost_burdened_share_pct": "town_cost_burdened_pct",
})
neighbors = data.loc[
    data["role"] == "neighboring_city",
    ["pair", "comparison_number", "city", "college_resident_share_pct",
     "median_gross_rent_income_pct", "rent_cost_burdened_share_pct"],
].rename(columns={
    "city": "neighboring_city",
    "college_resident_share_pct": "neighbor_student_share_pct",
    "median_gross_rent_income_pct": "neighbor_median_rent_income_pct",
    "rent_cost_burdened_share_pct": "neighbor_cost_burdened_pct",
})

# Match the places and calculate the differences.
comparisons = pd.merge(neighbors, towns, on="pair")
comparisons["student_share_difference_pp"] = (
    comparisons["town_student_share_pct"] - comparisons["neighbor_student_share_pct"]
).round(2)
comparisons["median_rent_income_difference_pp"] = (
    comparisons["town_median_rent_income_pct"] - comparisons["neighbor_median_rent_income_pct"]
).round(2)
comparisons["cost_burden_difference_pp"] = (
    comparisons["town_cost_burdened_pct"] - comparisons["neighbor_cost_burdened_pct"]
).round(2)
comparisons = comparisons[
    ["pair", "comparison_number", "college_town", "neighboring_city",
     "student_share_difference_pp", "median_rent_income_difference_pp",
     "cost_burden_difference_pp"]
].sort_values(["pair", "comparison_number"])
comparisons.to_csv(data_folder / "college_town_pair_summary.csv", index=False)

# Print averages for the four college towns and eight comparison cities.
print("Average resident-student share:")
print("College towns:", towns["town_student_share_pct"].mean().round(2))
print("Comparison cities:", neighbors["neighbor_student_share_pct"].mean().round(2))
print("\nAverage median rent-to-income:")
print("College towns:", towns["town_median_rent_income_pct"].mean().round(2))
print("Comparison cities:", neighbors["neighbor_median_rent_income_pct"].mean().round(2))
print("\nAverage renter cost-burden rate:")
print("College towns:", towns["town_cost_burdened_pct"].mean().round(2))
print("Comparison cities:", neighbors["neighbor_cost_burdened_pct"].mean().round(2))

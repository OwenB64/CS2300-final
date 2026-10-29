import pandas as pd
from matplotlib import pyplot as plt

# Run this script from the project folder.
data = pd.read_csv("data/college_town_comparisons.csv")
missouri_context = data.loc[data["pair"] == "Missouri-context"]
rent_percentages = missouri_context["median_gross_rent_income_pct"]
rent_percentages.index = missouri_context["city"]
rent_percentages.plot.bar()
plt.title("Median Gross Rent as a Percentage of Household Income")
plt.ylabel("Percent of household income")
plt.tight_layout()
plt.show()

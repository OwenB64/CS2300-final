from pathlib import Path

import pandas as pd
from matplotlib import pyplot as plt


data_dir = Path(__file__).resolve().parent.parent / "data"

pd.set_option("display.max_rows", 999)
pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", None)

b119 = pd.read_csv(data_dir / "B119.csv")
b64 = pd.read_csv(data_dir / "B64.csv")
b70 = pd.read_csv(data_dir / "B70.csv")
b71 = pd.read_csv(data_dir / "B71.csv")
b74 = pd.read_csv(data_dir / "B74.csv")

print("\n=== B119.csv ===")
print(b119)
print("\n=== B64.csv ===")
print(b64)
print("\n=== B70.csv ===")
print(b70)
print("\n=== B71.csv ===")
print(b71)
print("\n=== B74.csv ===")
print(b74)

rent_percentages = pd.to_numeric(b71.iloc[0, [1, 3, 5]])
rent_percentages.index = ["Columbia", "Jefferson City", "Springfield"]
rent_percentages.plot.bar()
plt.title("Median Gross Rent as a Percentage of Household Income")
plt.ylabel("Percent of household income")
plt.tight_layout()
plt.show()

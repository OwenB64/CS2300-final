from pathlib import Path

import pandas as pd


data_dir = Path(__file__).resolve().parent.parent / "data"

pd.set_option("display.max_rows", 999)
pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", None)

for csv_file in sorted(data_dir.glob("*.csv")):
    print(f"\n=== {csv_file.name} ===")
    data = pd.read_csv(csv_file)
    print(data)

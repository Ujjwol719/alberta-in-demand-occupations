"""Clean Alberta STEF data and load it into SQLite.

Input : data/raw/stef-2024-2026.xlsx (Alberta open data)
Output: data/processed/stef_clean.csv
        data/processed/alberta_jobs.db  (table: occupations)
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "stef-2024-2026.xlsx"
OUT_CSV = ROOT / "data" / "processed" / "stef_clean.csv"
OUT_DB = ROOT / "data" / "processed" / "alberta_jobs.db"

# Score so we can rank shortage -> surplus
SCORE = {
    "Notable Shortage": 2,
    "Mild Shortage": 1,
    "Relatively Balanced": 0,
    "Mild Surplus": -1,
    "Notable Surplus": -2,
}

DATA_KEYWORDS = ["data", "database", "statistic", "information systems", "software"]


def main() -> None:
    df = pd.read_excel(RAW, sheet_name="Labour Market Tightness", header=2)
    df.columns = ["noc_code", "occupation", "tightness"]
    df = df.dropna(subset=["noc_code", "occupation", "tightness"])
    df["noc_code"] = df["noc_code"].astype(int).astype(str).str.zfill(5)
    df["occupation"] = df["occupation"].str.strip()
    df["tightness"] = df["tightness"].str.strip()
    df["tightness_score"] = df["tightness"].map(SCORE)
    df["is_data_role"] = df["occupation"].str.lower().apply(
        lambda t: any(k in t for k in DATA_KEYWORDS)
    )
    df["forecast_period"] = "2024-2026"
    df["source"] = "Alberta STEF (open.alberta.ca)"

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_CSV, index=False)

    with sqlite3.connect(OUT_DB) as con:
        df.to_sql("occupations", con, if_exists="replace", index=False)
        con.execute("CREATE INDEX IF NOT EXISTS idx_score ON occupations(tightness_score)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_data ON occupations(is_data_role)")

    print(f"Rows cleaned: {len(df)}")
    print(df["tightness"].value_counts().to_string())
    print("\nData roles:")
    print(df[df["is_data_role"]][["noc_code", "occupation", "tightness"]].to_string(index=False))
    print(f"\nSaved: {OUT_CSV}\nSaved: {OUT_DB}")


if __name__ == "__main__":
    main()

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)


def load(name: str) -> pd.DataFrame:
    rows = json.loads((RAW / f"worldbank_{name}.json").read_text(encoding="utf-8"))
    df = pd.DataFrame(
        {
            "iso3": [r["countryiso3code"] for r in rows],
            "country": [r["country"]["value"] for r in rows],
            "year": [int(r["date"]) for r in rows],
            name: [r["value"] for r in rows],
        }
    )
    return df.dropna(subset=[name])


def main():
    names = ["gdp_pc_const", "population", "fertility", "life_expectancy"]
    merged = None
    for n in names:
        df = load(n)
        merged = df if merged is None else merged.merge(
            df, on=["iso3", "country", "year"], how="outer"
        )
    merged = merged.sort_values(["iso3", "year"]).reset_index(drop=True)
    out = CLEAN / "world_indicators.csv"
    merged.to_csv(out, index=False)
    print(merged.tail(10))
    print(f"saved {len(merged)} rows -> {out}")


if __name__ == "__main__":
    main()
import json
from pathlib import Path

import pandas as pd

from indicators import INDICATORS

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)


def load(name):
    rows = json.loads((RAW / f"worldbank_{name}.json").read_text(encoding="utf-8"))
    df = pd.DataFrame({
        "iso3": [r["countryiso3code"] for r in rows],
        "country": [r["country"]["value"] for r in rows],
        "year": [int(r["date"]) for r in rows],
        name: [r["value"] for r in rows],
    })
    return df.dropna(subset=[name])


def main(quiet=False):
    merged = None
    for n in INDICATORS:
        if not (RAW / f"worldbank_{n}.json").exists():
            continue
        df = load(n)
        merged = df if merged is None else merged.merge(
            df, on=["iso3", "country", "year"], how="outer")
    merged = merged.sort_values(["iso3", "year"]).reset_index(drop=True)
    out = CLEAN / "world_indicators.csv"
    merged.to_csv(out, index=False)
    if not quiet:
        print(f"[clean] saved {len(merged)} rows -> {out}")


if __name__ == "__main__":
    main()
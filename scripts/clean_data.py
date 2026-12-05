import json
import sys
from pathlib import Path

import pandas as pd

from indicators import INDICATORS

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"            # legacy shared locations (defaults)
CLEAN = ROOT / "data" / "clean"


def load(name, raw_dir):
    rows = json.loads((Path(raw_dir) / f"worldbank_{name}.json").read_text(encoding="utf-8"))
    df = pd.DataFrame({
        "iso3": [r["countryiso3code"] for r in rows],
        "country": [r["country"]["value"] for r in rows],
        "year": [int(r["date"]) for r in rows],
        name: [r["value"] for r in rows],
    })
    return df.dropna(subset=[name])


def main(raw_dir=RAW, clean_dir=CLEAN, quiet=False):
    raw_dir, clean_dir = Path(raw_dir), Path(clean_dir)
    clean_dir.mkdir(parents=True, exist_ok=True)
    merged = None
    for n in INDICATORS:
        if not (raw_dir / f"worldbank_{n}.json").exists():
            continue
        df = load(n, raw_dir)
        merged = df if merged is None else merged.merge(
            df, on=["iso3", "country", "year"], how="outer")
    if merged is None:
        sys.exit(f"No raw World Bank files found in {raw_dir}")
    merged = merged.sort_values(["iso3", "year"]).reset_index(drop=True)
    out = clean_dir / "world_indicators.csv"
    merged.to_csv(out, index=False)
    if not quiet:
        print(f"[clean] saved {len(merged)} rows -> {out}")
    return out


if __name__ == "__main__":
    main()

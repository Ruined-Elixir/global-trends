import datetime as dt
import json
import sys
from pathlib import Path

import requests

from indicators import INDICATORS

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"            # legacy shared location (default)
SOURCES = ROOT / "data" / "SOURCES.md"

DEFAULT_COUNTRIES = ["CHN", "USA", "JPN", "IND", "DEU", "CAN", "KOR", "GBR"]
DATE = "1960:2024"
HEADER = ("| Source | URL | Accessed | Code | Unit | License | Reliability |\n"
          "|---|---|---|---|---|---|---|\n")


def _fetch(code, countries):
    url = ("https://api.worldbank.org/v2/country/" + ";".join(countries)
           + f"/indicator/{code}")
    r = requests.get(url, params={"format": "json", "per_page": 20000,
                                  "date": DATE}, timeout=60)
    r.raise_for_status()
    payload = r.json()
    if len(payload) < 2 or payload[1] is None:
        raise RuntimeError(f"No data returned for {code}: {payload}")
    return payload[1]


def _log(sources_path, code, label):
    sources_path = Path(sources_path)
    sources_path.parent.mkdir(parents=True, exist_ok=True)
    if not sources_path.exists() or not sources_path.read_text(encoding="utf-8").strip():
        sources_path.write_text("# Data sources\n\n" + HEADER, encoding="utf-8")
    line = (f"| World Bank WDI | https://api.worldbank.org/v2/indicator/{code} "
            f"| {dt.date.today()} | {code} | {label} | CC BY 4.0 | high |\n")
    with sources_path.open("a", encoding="utf-8") as f:
        f.write(line)


def ensure(names, countries, raw_dir=RAW, sources_path=SOURCES, force=False):
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    for name in sorted(set(names)):
        ind = INDICATORS[name]
        path = raw_dir / f"worldbank_{name}.json"
        rows = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        have = {r["countryiso3code"] for r in rows}
        need = [c for c in countries if force or c not in have]
        if not need:
            print(f"[data] {name}: cached")
            continue
        print(f"[data] {name}: fetching {need}")
        new = _fetch(ind["code"], need)
        rows = [r for r in rows if r["countryiso3code"] not in need] + new
        path.write_text(json.dumps(rows), encoding="utf-8")
        _log(sources_path, ind["code"], ind["label"])


def main():
    """Legacy: fetch the default countries into the shared data/ folder."""
    ensure(INDICATORS.keys(), DEFAULT_COUNTRIES)


if __name__ == "__main__":
    sys.exit(main())

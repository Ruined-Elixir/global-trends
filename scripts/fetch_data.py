import json
import sys
from pathlib import Path

import requests

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

COUNTRIES = ["CHN", "USA", "JPN", "IND", "DEU", "CAN", "KOR", "GBR"]
INDICATORS = {
    "gdp_pc_const": "NY.GDP.PCAP.KD",     # constant 2015 US$
    "population": "SP.POP.TOTL",
    "fertility": "SP.DYN.TFRT.IN",
    "life_expectancy": "SP.DYN.LE00.IN",
}


def fetch(indicator: str) -> list[dict]:
    url = (
        "https://api.worldbank.org/v2/country/"
        + ";".join(COUNTRIES)
        + f"/indicator/{indicator}"
    )
    r = requests.get(
        url,
        params={"format": "json", "per_page": 20000, "date": "1960:2024"},
        timeout=60,
    )
    r.raise_for_status()
    payload = r.json()
    if len(payload) < 2 or payload[1] is None:
        raise RuntimeError(f"No data returned for {indicator}: {payload}")
    return payload[1]


def main():
    for name, code in INDICATORS.items():
        print(f"Fetching {name} ({code})...")
        rows = fetch(code)
        out = RAW / f"worldbank_{name}.json"
        out.write_text(json.dumps(rows), encoding="utf-8")
        print(f"  saved {len(rows)} rows -> {out}")


if __name__ == "__main__":
    sys.exit(main())
"""Download MLB injured-list transactions from the public MLB Stats API.

Usage: python src/pull_il.py DATA_DIR
Saves every transaction whose description mentions the injured list, month by month, to DATA_DIR/il_raw.csv.
The raw text is kept as-is (Bronze); parsing happens in SQL (Silver).
"""
import csv
import sys
from datetime import date
from pathlib import Path

import requests

URL = "https://statsapi.mlb.com/api/v1/transactions"


def months(start, end):
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        a = date(y, m, 1)
        b = date(y + (m == 12), m % 12 + 1, 1)
        yield a, min(b, end)
        y, m = b.year, b.month


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for a, b in months(date(2024, 3, 1), date(2026, 11, 30)):
        r = requests.get(URL, params={"sportId": 1, "startDate": a.isoformat(), "endDate": b.isoformat()}, timeout=60)
        for t in r.json().get("transactions", []):
            d = t.get("description", "")
            if "injured list" in d.lower():
                rows.append({"transaction_id": t["id"], "player_id": t.get("person", {}).get("id"),
                             "player_name": t.get("person", {}).get("fullName"), "date": t.get("date"),
                             "effective_date": t.get("effectiveDate"), "description": d})
    with open(out / "il_raw.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows):,} injured-list transactions")

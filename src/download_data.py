"""
Download Charlotte / Mecklenburg County building-permit records from the
county's public ArcGIS Feature Service and save them to data/permits.csv.

Source (public, no key required):
  https://meckgis.mecklenburgcountync.gov/server/rest/services/BuildingPermits/FeatureServer/0

The service caps each request at 2,000 rows, so we page through the whole
table with resultOffset. Run:  python src/download_data.py
"""

import csv
import os
import sys
import time

import requests

LAYER = (
    "https://meckgis.mecklenburgcountync.gov/server/rest/services/"
    "BuildingPermits/FeatureServer/0/query"
)

# Only the fields we actually use downstream (keeps the payload small).
FIELDS = [
    "permitnum", "permittype", "permitstat", "worktype", "projname",
    "projadd", "zipcode", "taxjuris", "typeofbldg", "occupancy",
    "numunits", "bldgcost", "totalsqft", "heatsqft", "issuedate",
    "compldate", "xcoord", "ycoord", "npa_number",
]

PAGE_SIZE = 2000
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
OUT_PATH = os.path.join(DATA_DIR, "permits.csv")


def fetch_page(offset):
    params = {
        "where": "1=1",
        "outFields": ",".join(FIELDS),
        "orderByFields": "objectid ASC",
        "resultOffset": offset,
        "resultRecordCount": PAGE_SIZE,
        "returnGeometry": "false",
        "f": "json",
    }
    r = requests.get(LAYER, params=params, timeout=60)
    r.raise_for_status()
    payload = r.json()
    if "error" in payload:
        raise RuntimeError(payload["error"])
    return [feat["attributes"] for feat in payload.get("features", [])]


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    offset, total = 0, 0
    with open(OUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        while True:
            rows = fetch_page(offset)
            if not rows:
                break
            for row in rows:
                writer.writerow({k: row.get(k) for k in FIELDS})
            total += len(rows)
            offset += PAGE_SIZE
            sys.stdout.write(f"\rDownloaded {total:,} permits...")
            sys.stdout.flush()
            if len(rows) < PAGE_SIZE:
                break
            time.sleep(0.1)  # be polite to the public server
    print(f"\nSaved {total:,} rows to {os.path.relpath(OUT_PATH)}")


if __name__ == "__main__":
    main()

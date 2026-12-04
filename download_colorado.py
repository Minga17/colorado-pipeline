"""Download Colorado's business entity registry into the bronze layer."""
from datetime import date
from pathlib import Path

import requests

DATASET_ID = "4ykn-tg5h"          # paste the ID from the API endpoint tab
URL = f"https://data.colorado.gov/resource/{DATASET_ID}.csv"
PAGE_SIZE = 50_000                # the API only sends a limited number of rows per request

out_dir = Path("bronze/colorado") / date.today().isoformat()
out_dir.mkdir(parents=True, exist_ok=True)

offset, page = 0, 0
while True:
    params = {"$limit": PAGE_SIZE, "$offset": offset, "$order": ":id"}
    response = requests.get(URL, params=params, timeout=120)
    response.raise_for_status()
    rows = response.text.count("\n") - 1          # minus the header line
    if rows <= 0:
        break
    (out_dir / f"page_{page:04d}.csv").write_text(response.text, encoding="utf-8")
    print(f"page {page}: {rows} rows")
    offset += PAGE_SIZE
    page += 1

print(f"Done: {offset // PAGE_SIZE} pages saved in {out_dir}")

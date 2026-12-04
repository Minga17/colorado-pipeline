# Colorado Business Registry Pipeline

Downloads Colorado's public business entity registry and cleans it into one row per company.

## Why I built this
As an aspiring IT student working toward a career in data engineering, I wanted to build a real ingestion pipeline instead of just reading about them. Two things caught my eye. First, the full registry has over 3.1 million companies, but the website's export quietly stopped at about 60,000 rows. Second, about 60% of company names had a status and a date glued to the end. The biggest lesson I learned was to never trust a download until you count the rows: my first file was missing 98% of the data.

## Source
- Dataset: Business Entities in Colorado (Colorado Information Marketplace)
- API: https://data.colorado.gov/resource/4ykn-tg5h.json (the downloader uses the .csv version)
- Cost: free, public
- Size: 3,147,347 companies (downloaded 2026-12-03)

## How to run
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python download_colorado.py      # bronze: about 3.1M rows in 63 pages of 50,000
python colorado_to_silver.py     # silver: one row per company in Parquet
python -m pytest                 # 6 tests
```

## Layers
- `bronze/colorado/DATE/page_XXXX.csv`: raw pages, untouched
- `silver/colorado.parquet`: cleaned, one row per `entityid`

## Silver columns
| Column | What it is | From raw column |
|---|---|---|
| entityid | Colorado's unique ID for the company | entityid |
| name | Company name with the status suffix removed | entityname |
| name_status | Status that was stuck to the name (e.g. Dissolved) | entityname |
| name_status_date | Date of that status | entityname |
| status | Official status | entitystatus |
| entity_type | Entity type code (e.g. DPC, DLLC) | entitytype |
| jurisdiction | Where it was formed | jurisdictonofformation |
| formed_on | Formation date, without the fake time | entityformdate |
| principaladdress1, principaladdress2, principalcity, principalstate | Main address | same names |
| principal_zip | ZIP as text, may be ZIP+4 | principalzipcode |
| principal_zip5 | First 5 digits of the ZIP | principalzipcode |

## Quirks found
- The website's export stops at about 60,000 rows; the downloader pages through the API to get all 3.1 million.
- Status and date are stuck to the end of the name ("X, Dissolved November 30, 1874"); about 60% of names have one.
- Status capitals are inconsistent ("delinquency cured", "reinstated").
- The name status and the entitystatus column use different words ("Dissolved" vs "Administratively Dissolved").
- The column name is misspelled: jurisdictonofformation.
- Dates carry a fake time (T00:00:00.000).
- Many old records have no address; ZIP codes may be ZIP+4.
- entityid is unique: 0 duplicates.

## Tests
`python -m pytest` runs 6 tests on small made-up files: splitting status and date, names with commas, names with no status, capitalization, ZIP codes kept as text, and one row per company.

# Colorado Business Registry Pipeline

Downloads Colorado's public business entity registry and cleans it into one row per company.

## Source
- URL: https://data.colorado.gov/resource/4ykn-tg5h.json
- Cost: free, public
- Size: 3,147,347 companies (downloaded 2026-12-03)

## How to run
(the venv, pip install -r requirements.txt, and the two python commands)

## Layers
- bronze/colorado/DATE/page_XXXX.csv: raw pages, untouched
- silver/colorado.parquet: cleaned, one row per entityid

## Silver columns
(one line per column: what it is and which raw column it comes from)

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
python -m pytest (6 tests)

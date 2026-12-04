"""Bronze to silver: one clean row per Colorado company, saved as Parquet."""
from pathlib import Path

import duckdb

MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
SUFFIX = rf"^(.*), ([A-Za-z ]+) ((?:{MONTHS}) \d{{1,2}}, \d{{4}})$"   # "NAME, Status Month D, YYYY"


def build_silver(bronze_glob, out_path):
    """Read every bronze CSV page and write one clean row per company."""
    duckdb.connect().execute(f"""
    COPY (
      SELECT
        entityid,
        trim(coalesce(nullif(regexp_extract(entityname, '{SUFFIX}', 1), ''), entityname)) AS name,
        nullif(upper(left(regexp_extract(entityname, '{SUFFIX}', 2), 1))
               || lower(substr(regexp_extract(entityname, '{SUFFIX}', 2), 2)), '')       AS name_status,
        try_strptime(nullif(regexp_extract(entityname, '{SUFFIX}', 3), ''), '%B %d, %Y')::DATE AS name_status_date,
        entitystatus                       AS status,
        entitytype                         AS entity_type,
        jurisdictonofformation             AS jurisdiction,
        CAST(entityformdate AS DATE)       AS formed_on,
        principaladdress1, principaladdress2, principalcity, principalstate,
        principalzipcode                   AS principal_zip,
        left(principalzipcode, 5)          AS principal_zip5
      FROM read_csv('{bronze_glob}', all_varchar = true, header = true)
      QUALIFY row_number() OVER (PARTITION BY entityid ORDER BY entityformdate) = 1
    ) TO '{out_path}' (FORMAT parquet)
    """)


if __name__ == "__main__":
    bronze = "bronze/colorado/*/page_*.csv"
    Path("silver").mkdir(exist_ok=True)
    build_silver(bronze, "silver/colorado.parquet")

    con = duckdb.connect()
    print(con.execute("SELECT count(*) FROM 'silver/colorado.parquet'").fetchone()[0], "companies")
    print(con.execute(f"SELECT count(*) - count(DISTINCT entityid) FROM read_csv('{bronze}', all_varchar=true)").fetchone()[0], "duplicate ids dropped")
    print(con.execute("SELECT name_status, count(*) FROM 'silver/colorado.parquet' GROUP BY 1 ORDER BY 2 DESC").fetchall())

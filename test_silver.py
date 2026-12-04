"""Tests for the bronze-to-silver step, run on tiny made-up files."""
import duckdb

from colorado_to_silver import build_silver

HEADER = ("entityid,entityname,entitystatus,entitytype,jurisdictonofformation,entityformdate,"
          "principaladdress1,principaladdress2,principalcity,principalstate,principalzipcode\n")


def run(tmp_path, rows):
    (tmp_path / "page_0000.csv").write_text(HEADER + rows)
    out = tmp_path / "silver.parquet"
    build_silver(str(tmp_path / "page_*.csv"), str(out))
    return duckdb.sql(f"SELECT * FROM '{out}' ORDER BY entityid").fetchall()


def test_splits_status_and_date(tmp_path):
    row = run(tmp_path, '1,"DENVER GAS COMPANY, Dissolved November 30, 1874",Administratively Dissolved,DPC,CO,1869-11-13T00:00:00.000,,,,,\n')[0]
    assert row[1] == "DENVER GAS COMPANY"
    assert row[2] == "Dissolved"
    assert str(row[3]) == "1874-11-30"


def test_name_without_status_stays_whole(tmp_path):
    row = run(tmp_path, '2,KUNER PICKLE COMPANY,Good Standing,DPC,CO,1884-01-01T00:00:00.000,,,,,\n')[0]
    assert row[1] == "KUNER PICKLE COMPANY"
    assert row[2] is None


def test_name_with_commas(tmp_path):
    row = run(tmp_path, '3,"A. CARBONE AND COMPANY, INC., Dissolved December 31, 1986",x,DPC,CO,1903-01-01T00:00:00.000,,,,,\n')[0]
    assert row[1] == "A. CARBONE AND COMPANY, INC."


def test_lowercase_status_gets_capital(tmp_path):
    row = run(tmp_path, '4,"X LLC, delinquency cured May 1, 2020",x,DLLC,CO,2019-01-01T00:00:00.000,,,,,\n')[0]
    assert row[2] == "Delinquency cured"


def test_zip_stays_text(tmp_path):
    row = run(tmp_path, '5,Y LLC,x,DLLC,CO,2020-01-01T00:00:00.000,1 Main,,Denver,CO,80222-7260\n')[0]
    assert row[-2] == "80222-7260"
    assert row[-1] == "80222"


def test_one_row_per_company(tmp_path):
    rows = run(tmp_path, '6,Z LLC,x,DLLC,CO,2020-01-01T00:00:00.000,,,,,\n'
                         '6,Z LLC,x,DLLC,CO,2020-01-01T00:00:00.000,,,,,\n')
    assert len(rows) == 1

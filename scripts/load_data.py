"""Download the Online Retail II dataset from the UCI repository and turn it
into a single CSV that DuckDB can read.

Source: https://archive.ics.uci.edu/dataset/502/online+retail+ii
The workbook has two sheets (2009-2010 and 2010-2011); they are stacked into
one table with a `source_sheet` column so the origin of every row is traceable.
"""
import pathlib
import zipfile
import urllib.request

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
ZIP = DATA / "online_retail_ii.zip"
XLSX = DATA / "online_retail_II.xlsx"
CSV = DATA / "online_retail_ii.csv"

COLUMNS = ["invoice", "stock_code", "description", "quantity",
           "invoice_date", "price", "customer_id", "country"]

if not ZIP.exists():
    print(f"downloading {URL}")
    urllib.request.urlretrieve(URL, ZIP)

if not XLSX.exists():
    with zipfile.ZipFile(ZIP) as z:
        z.extract("online_retail_II.xlsx", DATA)

if not CSV.exists():
    with open(CSV, "w") as out:
        first = True
        for sheet in pd.ExcelFile(XLSX).sheet_names:
            df = pd.read_excel(XLSX, sheet_name=sheet)
            df.columns = COLUMNS
            df["source_sheet"] = sheet
            df.to_csv(out, header=first, index=False)
            first = False
            print(f"wrote sheet {sheet}: {len(df):,} rows")

print(f"done: {CSV} ({sum(1 for _ in open(CSV)) - 1:,} rows)")

"""Load the cleaned dataset into DuckDB, run every query in sql/, save results."""
import pathlib, duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
con = duckdb.connect(str(ROOT / "retail.duckdb"))

def run(sql_file):
    sql = (ROOT / "sql" / sql_file).read_text()
    for stmt in [s.strip() for s in sql.split(";") if s.strip() and not all(l.strip().startswith("--") or not l.strip() for l in s.splitlines())]:
        con.execute(stmt)

run("00_load.sql")
run("01_clean_view.sql")

for sql_file in sorted(p.name for p in (ROOT / "sql").glob("0[2-9]*.sql")):
    df = con.sql((ROOT / "sql" / sql_file).read_text()).df()
    out = ROOT / "results" / sql_file.replace(".sql", ".csv")
    df.to_csv(out, index=False)
    print(f"== {sql_file}  ({len(df)} rows) -> {out.name}")
    print(df.to_string(index=False, max_rows=40))

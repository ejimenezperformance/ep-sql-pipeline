"""Run every SQL file in order (Bronze -> Silver -> Gold) with DuckDB.

Usage: python src/run_pipeline.py DATA_DIR [DB_PATH]
DATA_DIR holds pitches/*.parquet (src/pull_statcast.py) and il_raw.csv (src/pull_il.py).
"""
import sys
import time
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]


def run(data_dir, db_path=":memory:"):
    con = duckdb.connect(str(db_path))
    for f in sorted((ROOT / "sql").glob("*/*.sql")):
        t0 = time.time()
        con.execute(f.read_text(encoding="utf-8").replace("{{DATA}}", str(Path(data_dir).resolve())))
        print(f"{f.parent.name}/{f.name:<24} {time.time() - t0:5.1f}s")
    return con


if __name__ == "__main__":
    con = run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ROOT / "data" / "pipeline.duckdb")
    for t in ["bronze_pitches", "silver_pitches", "bronze_il", "silver_il", "gold_outings", "gold_alerts"]:
        print(f"{t:<16} {con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:>10,} rows")
    print(con.execute("SELECT * FROM gold_summary").df().to_string(index=False))

from pathlib import Path
import sqlite3
import pandas as pd
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--db", required=True, type=Path)
args = parser.parse_args()
project_dir = Path(__file__).resolve().parent.parent
sql_path = project_dir / "sql" / "extract_training_pairs.sql"
sql = sql_path.read_text(encoding="utf-8")
db_path = args.db.resolve()
conn = sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True)
pairs = pd.read_sql_query(sql, conn)
conn.close()
absolute_errors = (pairs["next_lap_time"] - pairs["lap_time"]).abs()
mae_seconds = absolute_errors.mean()
print(f"Training pairs: {len(pairs)}")
print(f"Baseline MAE: {mae_seconds:.3f} seconds")
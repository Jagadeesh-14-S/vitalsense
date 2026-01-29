import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path('predictions.db')
OUT_CSV = Path('predictions_export.csv')

if not DB_PATH.exists():
    print("No database found at", DB_PATH)
else:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM predictions ORDER BY id", conn)
    conn.close()
    df.to_csv(OUT_CSV, index=False)
    print(f"Exported {len(df)} rows to {OUT_CSV}")

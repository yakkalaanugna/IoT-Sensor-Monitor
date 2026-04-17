"""
Storage Module
Saves anomaly results into a SQLite database for persistent querying
and also keeps CSV export functionality.
"""

import os
import sqlite3
import pandas as pd


# --- Paths ---
BASE_DIR = os.path.join(os.path.dirname(__file__), "..")
ANOMALY_CSV = os.path.join(BASE_DIR, "data", "anomaly_results.csv")
DB_PATH = os.path.join(BASE_DIR, "data", "sensor_data.db")
TABLE_NAME = "sensor_readings"


def get_connection(db_path=DB_PATH):
    """Return a SQLite connection (creates file if needed)."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    return sqlite3.connect(db_path)


def save_to_sqlite(df=None, csv_path=ANOMALY_CSV, db_path=DB_PATH):
    """
    Load anomaly results and insert into SQLite.
    Accepts a DataFrame directly or reads from CSV.
    """
    if df is None:
        df = pd.read_csv(csv_path)

    conn = get_connection(db_path)
    df.to_sql(TABLE_NAME, conn, if_exists="replace", index=False)
    conn.close()
    print(f"[Storage] Saved {len(df)} rows to SQLite -> {db_path} (table: {TABLE_NAME})")


def load_from_sqlite(db_path=DB_PATH):
    """Read all sensor readings from SQLite into a DataFrame."""
    conn = get_connection(db_path)
    df = pd.read_sql(f"SELECT * FROM {TABLE_NAME}", conn)
    conn.close()
    print(f"[Storage] Loaded {len(df)} rows from SQLite")
    return df


def run_storage():
    """Read anomaly CSV and persist to SQLite."""
    save_to_sqlite()


# --- Run directly ---
if __name__ == "__main__":
    run_storage()

"""
Capstone Project: Sales Intelligence Platform
Deliverable: load_to_db.py

Description:
    Reads cleaned CSVs from /cleaned_data and loads them into
    a PostgreSQL database using SQLAlchemy and pandas .to_sql().
    Also demonstrates UPDATE and DELETE operations.

Usage:
    1. Update DB_CONFIG below with your credentials.
    2. Run schema.sql first to create the tables.
    3. Run: python load_to_db.py

Requirements:
    pip install pandas sqlalchemy psycopg2-binary
"""

import pandas as pd
from sqlalchemy import create_engine, text
import os

# ============================================================
# DATABASE CONFIG — Update these values
# ============================================================
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "sales_db",     # your DB name
    "user": "postgres",         # your username
    "password": "your_password" # your password
}

# Build connection string
conn_str = (
    f"postgresql+psycopg2://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
)

engine = create_engine(conn_str)

# ============================================================
# PATHS TO CLEANED CSVs
# ============================================================
DATA_DIR = "cleaned_data"

files = {
    "dim_date":     os.path.join(DATA_DIR, "dim_date.csv"),
    "dim_customer": os.path.join(DATA_DIR, "dim_customer.csv"),
    "dim_product":  os.path.join(DATA_DIR, "dim_product.csv"),
    "dim_location": os.path.join(DATA_DIR, "dim_location.csv"),
    "dim_payment":  os.path.join(DATA_DIR, "dim_payment.csv"),
    "fact_sales":   os.path.join(DATA_DIR, "fact_sales.csv"),
}

# Load order matters: dimensions first, then fact
LOAD_ORDER = [
    "dim_date", "dim_customer", "dim_product",
    "dim_location", "dim_payment", "fact_sales"
]


# ============================================================
# FUNCTION: Load a single table
# ============================================================
def load_table(table_name: str, filepath: str, engine) -> None:
    """Read a CSV and insert rows into PostgreSQL via to_sql()."""
    print(f"\n[LOADING] {table_name}...")

    df = pd.read_csv(filepath)

    # Use 'replace' to overwrite — safe for re-runs during dev.
    # Switch to 'append' in production once schema is stable.
    df.to_sql(
        name=table_name,
        con=engine,
        if_exists="replace",   # options: 'replace', 'append', 'fail'
        index=False,
        chunksize=500           # batch inserts for performance
    )

    print(f"  -> {len(df):,} rows inserted into '{table_name}'")


# ============================================================
# FUNCTION: Update old records (example)
# ============================================================
def remove_old_records(engine, cutoff_year: int = 2020) -> None:
    """
    Example: Remove any fact_sales rows where the order year
    is before the cutoff (data refresh / data quality step).
    """
    sql = text("""
        DELETE FROM fact_sales
        WHERE date_key IN (
            SELECT date_key FROM dim_date
            WHERE year < :cutoff_year
        )
    """)
    with engine.connect() as conn:
        result = conn.execute(sql, {"cutoff_year": cutoff_year})
        conn.commit()
        print(f"\n[CLEANUP] Removed {result.rowcount} rows before {cutoff_year}")


# ============================================================
# FUNCTION: Auto-refresh fact table from cleaned CSV
# ============================================================
def refresh_fact_table(engine, filepath: str) -> None:
    """
    Truncate and reload fact_sales from the latest cleaned CSV.
    Use this for periodic refreshes when source data updates.
    """
    print("\n[REFRESH] Truncating fact_sales...")
    with engine.connect() as conn:
        conn.execute(text("TRUNCATE TABLE fact_sales RESTART IDENTITY CASCADE"))
        conn.commit()

    df = pd.read_csv(filepath)
    df.to_sql("fact_sales", con=engine, if_exists="append", index=False, chunksize=500)
    print(f"  -> fact_sales refreshed with {len(df):,} rows")


# ============================================================
# MAIN EXECUTION
# ============================================================
if __name__ == "__main__":

    print("=" * 55)
    print("  Sales Intelligence Platform — DB Loader")
    print("=" * 55)

    # Step 1: Test connection
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("\n[OK] Database connection successful.")
    except Exception as e:
        print(f"\n[ERROR] Cannot connect to database: {e}")
        raise SystemExit(1)

    # Step 2: Load dimension tables first, then fact
    for table in LOAD_ORDER:
        filepath = files[table]
        if not os.path.exists(filepath):
            print(f"[SKIP] {filepath} not found. Run data_cleaning.ipynb first.")
            continue
        load_table(table, filepath, engine)

    # Step 3: Optional cleanup — remove records before 2020
    # remove_old_records(engine, cutoff_year=2020)

    # Step 4: Optional full refresh of fact table
    # refresh_fact_table(engine, files["fact_sales"])

    print("\n" + "=" * 55)
    print("  All tables loaded successfully!")
    print("  Connect your BI tool to the 'sales_db' database.")
    print("=" * 55)

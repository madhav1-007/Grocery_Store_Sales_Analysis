
import sqlite3
import pandas as pd
from pathlib import Path

# ==========================================
# GROCERY STORE SALES ANALYSIS
# SQLITE DATABASE CREATION
# ==========================================

# 1. Project paths
BASE_DIR = Path(__file__).resolve().parents[2]

CSV_PATH = BASE_DIR / "data/processed/grocery_sales_cleaned.csv"
DB_DIR = BASE_DIR / "data/database"
DB_PATH = DB_DIR / "grocery_sales.db"

DB_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("GROCERY STORE SALES - DATABASE CREATION")
print("=" * 60)

# 2. Check if cleaned dataset exists
if not CSV_PATH.exists():
    raise FileNotFoundError(
        "Cleaned dataset not found. Run clean_data.py first."
    )

# 3. Load cleaned dataset
df = pd.read_csv(CSV_PATH)

print("\nDataset loaded successfully.")
print("Total records:", len(df))
print("Total columns:", len(df.columns))

# 4. Validate required columns
required_columns = [
    "date", "sku", "brand", "segment",
    "category", "channel", "region",
    "pack_type", "price_unit", "promotion_flag",
    "delivery_days", "stock_available",
    "delivered_qty", "units_sold", "revenue"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Required columns missing: {missing_columns}"
    )

# 5. Connect to SQLite
connection = sqlite3.connect(DB_PATH)

try:

    # 6. Store cleaned data in sales table
    df.to_sql(
        "sales",
        connection,
        if_exists="replace",
        index=False
    )

    print("\nSales table created successfully.")

    # 7. Create indexes for faster queries
    cursor = connection.cursor()

    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(date)"
    )

    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_sales_sku ON sales(sku)"
    )

    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_sales_category ON sales(category)"
    )

    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_sales_channel ON sales(channel)"
    )

    connection.commit()

    print("Database indexes created successfully.")

    # 8. Verify database records
    result = pd.read_sql_query(
        "SELECT COUNT(*) AS total_records FROM sales",
        connection
    )

    print("\nDATABASE VERIFICATION")
    print(result)

    # 9. Display sample records
    sample = pd.read_sql_query(
        "SELECT * FROM sales LIMIT 5",
        connection
    )

    print("\nFIRST FIVE DATABASE RECORDS")
    print(sample)

    # 10. Display table information
    schema = pd.read_sql_query(
        "PRAGMA table_info(sales)",
        connection
    )

    print("\nDATABASE TABLE STRUCTURE")
    print(schema[["name", "type"]])

    # 11. Database summary
    summary = pd.read_sql_query(
        """
        SELECT
            COUNT(*) AS total_records,
            COUNT(DISTINCT sku) AS unique_products,
            COUNT(DISTINCT category) AS total_categories,
            ROUND(SUM(revenue), 2) AS total_revenue,
            SUM(units_sold) AS total_units_sold
        FROM sales
        """,
        connection
    )

    print("\nDATABASE SUMMARY")
    print(summary)

    # Save database summary
    summary.to_csv(
        BASE_DIR / "reports/database_summary.csv",
        index=False
    )

    print("\nDATABASE CREATED SUCCESSFULLY!")
    print("Database location:", DB_PATH)

finally:
    connection.close()

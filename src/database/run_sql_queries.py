
import sqlite3
import pandas as pd
import re
from pathlib import Path

# ==========================================
# GROCERY STORE SALES ANALYSIS
# SQL QUERY EXECUTION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

DB_PATH = BASE_DIR / "data/database/grocery_sales.db"
SQL_PATH = BASE_DIR / "sql/analysis_queries.sql"
OUTPUT_DIR = BASE_DIR / "reports/sql_results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("GROCERY STORE SALES - SQL ANALYSIS")
print("=" * 60)

# Check required files
if not DB_PATH.exists():
    raise FileNotFoundError("SQLite database not found.")

if not SQL_PATH.exists():
    raise FileNotFoundError("SQL query file not found.")

# Read SQL file
sql_content = SQL_PATH.read_text(encoding="utf-8")

# Separate queries using QUERY comments
parts = re.split(
    r"-- QUERY:\s*([A-Za-z0-9_]+)\s*\n",
    sql_content
)

connection = sqlite3.connect(DB_PATH)

try:

    executed = 0

    for i in range(1, len(parts), 2):

        query_name = parts[i].strip()
        query = parts[i + 1].strip()

        if not query:
            continue

        print("\n" + "-" * 60)
        print(f"QUERY {executed + 1}: {query_name}")
        print("-" * 60)

        # Execute SQL query
        result = pd.read_sql_query(query, connection)

        # Display results
        print(result.to_string(index=False))

        # Save results
        output_file = OUTPUT_DIR / f"{query_name}.csv"

        result.to_csv(output_file, index=False)

        print("\nResult saved:", output_file.name)

        executed += 1

    print("\n" + "=" * 60)
    print("SQL ANALYSIS COMPLETED SUCCESSFULLY!")
    print("Total queries executed:", executed)
    print("Results folder:", OUTPUT_DIR)
    print("=" * 60)

finally:
    connection.close()

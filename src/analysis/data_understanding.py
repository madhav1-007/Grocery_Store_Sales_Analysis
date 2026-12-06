
import pandas as pd
import os

# =========================================
# GROCERY STORE SALES ANALYSIS
# DATA UNDERSTANDING
# =========================================

# Dataset location
DATA_PATH = "data/raw/FMCG_2022_2024.csv"

# Load dataset
df = pd.read_csv(DATA_PATH)

print("\n========== DATASET OVERVIEW ==========")

# 1. Number of rows and columns
print("Total Rows:", df.shape[0])
print("Total Columns:", df.shape[1])

# 2. Display first five records
print("\n========== FIRST FIVE RECORDS ==========")
print(df.head())

# 3. Display all column names
print("\n========== COLUMN NAMES ==========")
print(df.columns.tolist())

# 4. Check data types
print("\n========== DATA TYPES ==========")
print(df.dtypes)

# 5. Check missing values
print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

# 6. Check duplicate records
print("\n========== DUPLICATES ==========")
print("Duplicate Rows:", df.duplicated().sum())

# 7. Convert date column
df["date"] = pd.to_datetime(df["date"], errors="coerce")

print("\n========== DATE INFORMATION ==========")
print("Start Date:", df["date"].min())
print("End Date:", df["date"].max())

# 8. Numerical summary
print("\n========== NUMERICAL SUMMARY ==========")
print(df.describe())

# 9. Categorical information
print("\n========== CATEGORY INFORMATION ==========")

for column in ["brand", "segment", "category",
               "channel", "region", "pack_type"]:

    print("\n", column.upper())
    print(df[column].value_counts())

# 10. Check negative values
print("\n========== NEGATIVE VALUES ==========")

for column in ["price_unit", "delivery_days",
               "stock_available", "delivered_qty",
               "units_sold"]:

    print(column, ":", (df[column] < 0).sum())

# 11. Save quality report
os.makedirs("reports", exist_ok=True)

report = pd.DataFrame({
    "Column": df.columns,
    "Missing Values": df.isnull().sum().values,
    "Unique Values": df.nunique().values
})

report.to_csv(
    "reports/data_quality_report.csv",
    index=False
)

print("\nDATA UNDERSTANDING COMPLETED!")
print("Quality report saved successfully.")

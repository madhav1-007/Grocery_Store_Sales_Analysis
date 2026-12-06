
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# GROCERY STORE SALES ANALYSIS
# DATA PREPROCESSING AND CLEANING
# ==========================================

# Find project directory automatically
BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = BASE_DIR / "data/raw/FMCG_2022_2024.csv"
OUTPUT_FILE = BASE_DIR / "data/processed/grocery_sales_cleaned.csv"
CLEANING_REPORT = BASE_DIR / "reports/cleaning_summary.csv"
OUTLIER_REPORT = BASE_DIR / "reports/outlier_report.csv"

# Create output directories
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
CLEANING_REPORT.parent.mkdir(parents=True, exist_ok=True)

# Load original dataset
df = pd.read_csv(INPUT_FILE)

original_rows = len(df)

print("=" * 60)
print("GROCERY STORE SALES - DATA CLEANING")
print("=" * 60)

print("Original records:", original_rows)

# Track cleaning operations
summary = []

def record_step(step, before, after):
    summary.append({
        "Operation": step,
        "Records Before": before,
        "Records After": after,
        "Records Removed": before - after
    })

# ------------------------------------------
# 1. REMOVE DUPLICATE RECORDS
# ------------------------------------------

before = len(df)

df = df.drop_duplicates().copy()

record_step("Duplicate removal", before, len(df))

print("\n1. Duplicate records removed:", before - len(df))

# ------------------------------------------
# 2. HANDLE MISSING VALUES
# ------------------------------------------

print("\n2. Handling missing values")

# Convert date column
df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)

# Remove records with invalid or missing dates
before = len(df)

df = df.dropna(subset=["date"]).copy()

record_step("Invalid or missing dates", before, len(df))

# Numerical columns
numerical_columns = [
    "price_unit",
    "delivery_days",
    "stock_available",
    "delivered_qty",
    "units_sold"
]

# Categorical columns
categorical_columns = [
    "sku",
    "brand",
    "segment",
    "category",
    "channel",
    "region",
    "pack_type"
]

# Convert numerical values
for column in numerical_columns:
    df[column] = pd.to_numeric(
        df[column], errors="coerce"
    )

# Fill missing numerical values with median
for column in numerical_columns:

    missing = df[column].isnull().sum()

    if missing > 0:
        median_value = df[column].median()

        if pd.notna(median_value):
            df[column] = df[column].fillna(median_value)

# Fill missing categorical values with mode
for column in categorical_columns:

    if df[column].isnull().sum() > 0:

        mode_values = df[column].mode()

        if not mode_values.empty:
            df[column] = df[column].fillna(
                mode_values.iloc[0]
            )
        else:
            df[column] = df[column].fillna("Unknown")

print("Missing values handled.")

# ------------------------------------------
# 3. STANDARDIZE CATEGORICAL DATA
# ------------------------------------------

print("\n3. Standardizing categorical values")

for column in categorical_columns:

    df[column] = (
        df[column]
        .astype(str)
        .str.strip()
    )

# Standardize promotion flag
df["promotion_flag"] = (
    df["promotion_flag"]
    .astype(str)
    .str.strip()
)

print("Categorical values standardized.")

# ------------------------------------------
# 4. HANDLE INVALID NEGATIVE VALUES
# ------------------------------------------

print("\n4. Handling negative values")

before = len(df)

invalid_columns = numerical_columns

invalid_mask = (
    df[invalid_columns].lt(0).any(axis=1)
)

invalid_records = df[invalid_mask].copy()

print("Invalid records identified:", len(invalid_records))

if len(invalid_records) > 0:
    print("\nInvalid records:")
    print(invalid_records[
        ["date", "sku"] + invalid_columns
    ])

# Remove records containing negative business values
df = df[~invalid_mask].copy()

record_step("Invalid negative values", before, len(df))

# ------------------------------------------
# 5. OUTLIER DETECTION USING IQR
# ------------------------------------------

print("\n5. Detecting outliers using IQR")

outlier_results = []

for column in numerical_columns:

    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)

    IQR = Q3 - Q1

    lower_limit = Q1 - 1.5 * IQR
    upper_limit = Q3 + 1.5 * IQR

    outliers = df[
        (df[column] < lower_limit) |
        (df[column] > upper_limit)
    ]

    outlier_results.append({
        "Column": column,
        "Lower Limit": lower_limit,
        "Upper Limit": upper_limit,
        "Outlier Count": len(outliers)
    })

    print(column, ":", len(outliers), "outliers")

# Save outlier report
pd.DataFrame(outlier_results).to_csv(
    OUTLIER_REPORT,
    index=False
)

# Important: Valid outliers are retained.
# We only identify them, not automatically delete them.

# ------------------------------------------
# 6. FEATURE ENGINEERING
# ------------------------------------------

print("\n6. Creating new features")

df["revenue"] = (
    df["price_unit"] * df["units_sold"]
)

df["year"] = df["date"].dt.year

df["month"] = df["date"].dt.month

df["month_name"] = df["date"].dt.month_name()

df["day_name"] = df["date"].dt.day_name()

df["day_of_week"] = df["date"].dt.dayofweek

df["inventory_value"] = (
    df["stock_available"] * df["price_unit"]
)

df["stock_status"] = np.where(
    df["stock_available"] <= 0,
    "Out of Stock",
    "Available"
)

# ------------------------------------------
# 7. FINAL DATA VALIDATION
# ------------------------------------------

print("\n7. Final validation")

print("Final records:", len(df))
print("Final columns:", len(df.columns))

print("Remaining missing values:",
      df.isnull().sum().sum())

print("Remaining duplicates:",
      df.duplicated().sum())

print("Remaining negative business values:",
      (df[invalid_columns] < 0).sum().sum())

# ------------------------------------------
# 8. SAVE CLEANED DATASET
# ------------------------------------------

df.to_csv(OUTPUT_FILE, index=False)

# Save cleaning summary
record_step("Final cleaning result", original_rows, len(df))

pd.DataFrame(summary).to_csv(
    CLEANING_REPORT,
    index=False
)

print("\n" + "=" * 60)
print("DATA CLEANING COMPLETED SUCCESSFULLY")
print("=" * 60)

print("Original records:", original_rows)
print("Cleaned records:", len(df))
print("Records removed:", original_rows - len(df))

print("\nCleaned dataset saved at:")
print(OUTPUT_FILE)

print("\nCleaning report saved at:")
print(CLEANING_REPORT)

print("\nOutlier report saved at:")
print(OUTLIER_REPORT)

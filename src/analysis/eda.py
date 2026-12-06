
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# =============================================
# GROCERY STORE SALES ANALYSIS
# EXPLORATORY DATA ANALYSIS AND VISUALIZATION
# =============================================

# 1. Project paths
BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "data/processed/grocery_sales_cleaned.csv"
CHART_DIR = BASE_DIR / "reports/charts"

CHART_DIR.mkdir(parents=True, exist_ok=True)

# 2. Load cleaned dataset
df = pd.read_csv(DATA_PATH)

df["date"] = pd.to_datetime(df["date"])

# 3. Set visualization style
sns.set_theme(style="whitegrid", palette="deep")

plt.rcParams["figure.figsize"] = (12, 6)
plt.rcParams["figure.dpi"] = 120

# 4. Ensure revenue is available
df["revenue"] = df["price_unit"] * df["units_sold"]

print("=" * 60)
print("GROCERY STORE SALES - EXPLORATORY DATA ANALYSIS")
print("=" * 60)

print("\nTotal Records:", len(df))
print("Total Revenue:", round(df["revenue"].sum(), 2))
print("Total Units Sold:", df["units_sold"].sum())

# ---------------------------------------------
# CHART 1: DAILY SALES TREND
# ---------------------------------------------

daily_sales = (
    df.groupby("date")["revenue"]
    .sum()
    .sort_index()
)

daily_average = daily_sales.rolling(
    window=30, min_periods=1
).mean()

plt.figure(figsize=(14, 6))

plt.plot(
    daily_sales.index,
    daily_sales.values,
    alpha=0.35,
    label="Daily Revenue"
)

plt.plot(
    daily_average.index,
    daily_average.values,
    linewidth=2,
    label="30-Day Moving Average"
)

plt.title("Daily Grocery Store Revenue Trend")
plt.xlabel("Date")
plt.ylabel("Revenue")
plt.legend()
plt.tight_layout()

plt.savefig(CHART_DIR / "01_daily_sales_trend.png")
plt.close()

print("\nChart 1 generated: Daily Sales Trend")

# ---------------------------------------------
# CHART 2: MONTHLY REVENUE
# ---------------------------------------------

monthly_revenue = (
    df.groupby(df["date"].dt.to_period("M"))["revenue"]
    .sum()
)

monthly_revenue.index = monthly_revenue.index.astype(str)

plt.figure(figsize=(15, 6))

sns.barplot(
    x=monthly_revenue.index,
    y=monthly_revenue.values
)

plt.title("Monthly Grocery Store Revenue")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.xticks(rotation=90)
plt.tight_layout()

plt.savefig(CHART_DIR / "02_monthly_revenue.png")
plt.close()

print("Chart 2 generated: Monthly Revenue")

# ---------------------------------------------
# CHART 3: CATEGORY-WISE REVENUE
# ---------------------------------------------

category_revenue = (
    df.groupby("category")["revenue"]
    .sum()
    .sort_values(ascending=False)
)

plt.figure(figsize=(11, 6))

sns.barplot(
    x=category_revenue.values,
    y=category_revenue.index
)

plt.title("Revenue by Product Category")
plt.xlabel("Total Revenue")
plt.ylabel("Product Category")
plt.tight_layout()

plt.savefig(CHART_DIR / "03_category_revenue.png")
plt.close()

print("Chart 3 generated: Category Revenue")

# ---------------------------------------------
# CHART 4: TOP 10 BEST-SELLING PRODUCTS
# ---------------------------------------------

top_products = (
    df.groupby("sku")["units_sold"]
    .sum()
    .nlargest(10)
    .sort_values()
)

plt.figure(figsize=(11, 6))

sns.barplot(
    x=top_products.values,
    y=top_products.index
)

plt.title("Top 10 Best-Selling Grocery Products")
plt.xlabel("Total Units Sold")
plt.ylabel("Product SKU")
plt.tight_layout()

plt.savefig(CHART_DIR / "04_top_products.png")
plt.close()

print("Chart 4 generated: Top Products")

# ---------------------------------------------
# CHART 5: INVENTORY ANALYSIS
# ---------------------------------------------

inventory_by_category = (
    df.groupby("category")["stock_available"]
    .mean()
    .sort_values(ascending=False)
)

plt.figure(figsize=(11, 6))

sns.barplot(
    x=inventory_by_category.index,
    y=inventory_by_category.values
)

plt.title("Average Available Inventory by Category")
plt.xlabel("Product Category")
plt.ylabel("Average Available Stock")
plt.xticks(rotation=25)
plt.tight_layout()

plt.savefig(CHART_DIR / "05_inventory_analysis.png")
plt.close()

print("Chart 5 generated: Inventory Analysis")

# ---------------------------------------------
# CHART 6: PROMOTION ANALYSIS
# ---------------------------------------------

promotion_analysis = (
    df.groupby("promotion_flag")
    .agg(
        Average_Units_Sold=("units_sold", "mean"),
        Total_Units_Sold=("units_sold", "sum")
    )
)

promotion_analysis.index = promotion_analysis.index.map({
    0: "No Promotion",
    1: "Promotion"
})

plt.figure(figsize=(9, 6))

sns.barplot(
    data=promotion_analysis.reset_index(),
    x="promotion_flag",
    y="Average_Units_Sold"
)

plt.title("Average Units Sold: Promotion vs No Promotion")
plt.xlabel("Promotion Status")
plt.ylabel("Average Units Sold")
plt.tight_layout()

plt.savefig(CHART_DIR / "06_promotion_analysis.png")
plt.close()

print("Chart 6 generated: Promotion Analysis")

# ---------------------------------------------
# CHART 7: SALES CHANNEL DISTRIBUTION
# ---------------------------------------------

channel_revenue = (
    df.groupby("channel")["revenue"]
    .sum()
    .sort_values(ascending=False)
)

plt.figure(figsize=(9, 7))

plt.pie(
    channel_revenue.values,
    labels=channel_revenue.index,
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Revenue Distribution by Sales Channel")
plt.tight_layout()

plt.savefig(CHART_DIR / "07_channel_distribution.png")
plt.close()

print("Chart 7 generated: Channel Distribution")

# ---------------------------------------------
# CHART 8: DAY-WISE SALES ANALYSIS
# ---------------------------------------------

day_order = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

df["day_name"] = df["date"].dt.day_name()

weekday_sales = (
    df.groupby("day_name")["revenue"]
    .mean()
    .reindex(day_order)
)

plt.figure(figsize=(11, 6))

sns.barplot(
    x=weekday_sales.index,
    y=weekday_sales.values
)

plt.title("Average Revenue by Day of Week")
plt.xlabel("Day")
plt.ylabel("Average Revenue per Record")
plt.xticks(rotation=20)
plt.tight_layout()

plt.savefig(CHART_DIR / "08_weekday_sales.png")
plt.close()

print("Chart 8 generated: Day-wise Sales")

# ---------------------------------------------
# BUSINESS INSIGHTS
# ---------------------------------------------

print("\n" + "=" * 60)
print("IMPORTANT BUSINESS INSIGHTS")
print("=" * 60)

print("\n1. Total Revenue:",
      round(df["revenue"].sum(), 2))

print("\n2. Total Units Sold:",
      df["units_sold"].sum())

print("\n3. Highest Revenue Category:",
      category_revenue.idxmax())

print("\n4. Best-Selling Product:",
      df.groupby("sku")["units_sold"].sum().idxmax())

print("\n5. Highest Revenue Channel:",
      channel_revenue.idxmax())

print("\n6. Highest Revenue Month:",
      monthly_revenue.idxmax())

print("\n7. Highest Average Sales Day:",
      weekday_sales.idxmax())

# ---------------------------------------------
# SAVE ANALYSIS REPORT
# ---------------------------------------------

summary = pd.DataFrame({
    "Metric": [
        "Total Revenue",
        "Total Units Sold",
        "Highest Revenue Category",
        "Best-Selling Product",
        "Highest Revenue Channel",
        "Highest Revenue Month",
        "Highest Average Sales Day"
    ],
    "Value": [
        round(df["revenue"].sum(), 2),
        df["units_sold"].sum(),
        category_revenue.idxmax(),
        df.groupby("sku")["units_sold"].sum().idxmax(),
        channel_revenue.idxmax(),
        monthly_revenue.idxmax(),
        weekday_sales.idxmax()
    ]
})

summary.to_csv(
    BASE_DIR / "reports/business_insights.csv",
    index=False
)

print("\n" + "=" * 60)
print("EDA COMPLETED SUCCESSFULLY!")
print("All 8 charts saved in reports/charts/")
print("Business insights saved in reports/business_insights.csv")
print("=" * 60)

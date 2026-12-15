"""
Phase 1: Dataset Profiling Script
---------------------------------
Reads the raw Sample-Superstore.csv file and prints a beginner-friendly
summary of its structure, missing values, duplicates, date ranges,
numeric anomalies, and core KPI baselines.
"""

import pandas as pd

# 1. Load the raw CSV file using windows-1252 encoding
RAW_PATH = "data/Sample-Superstore.csv"
df = pd.read_csv(RAW_PATH, encoding="windows-1252")

print("=== 1. BASIC SHAPE & COLUMNS ===")
print(f"Total Rows: {len(df)}")
print(f"Total Columns: {len(df.columns)}")
print("\nColumn Data Types:")
print(df.dtypes)

# 2. Check for missing (null) values in every column
print("\n=== 2. MISSING (NULL) VALUES ===")
null_counts = df.isnull().sum()
print(null_counts[null_counts > 0] if null_counts.sum() > 0 else "No null values found.")

# 3. Check for duplicate rows
print("\n=== 3. DUPLICATE CHECKS ===")
exact_dups = df.duplicated().sum()
row_id_dups = df["Row ID"].duplicated().sum()
order_prod_dups = df.duplicated(subset=["Order ID", "Product ID"]).sum()
print(f"Exact duplicate rows: {exact_dups}")
print(f"Duplicate Row IDs: {row_id_dups}")
print(f"Duplicate (Order ID, Product ID) pairs: {order_prod_dups}")

# 4. Parse dates and check date ranges + Ship Date < Order Date
print("\n=== 4. DATE RANGES & ANOMALIES ===")
order_dt = pd.to_datetime(df["Order Date"], errors="coerce")
ship_dt = pd.to_datetime(df["Ship Date"], errors="coerce")

print(f"Unparseable Order Dates: {order_dt.isnull().sum()}")
print(f"Unparseable Ship Dates: {ship_dt.isnull().sum()}")
print(f"Order Date range: {order_dt.min().date()} to {order_dt.max().date()}")
print(f"Ship Date range:  {ship_dt.min().date()} to {ship_dt.max().date()}")

ship_before_order = (ship_dt < order_dt).sum()
print(f"Rows with Ship Date < Order Date: {ship_before_order}")

# 5. Numeric range checks (Sales, Quantity, Discount, Profit)
print("\n=== 5. NUMERIC ANOMALY CHECKS ===")
print(f"Sales <= 0: {(df['Sales'] <= 0).sum()}")
print(f"Quantity <= 0: {(df['Quantity'] <= 0).sum()}")
print(f"Discount < 0 or > 1: {((df['Discount'] < 0) | (df['Discount'] > 1)).sum()}")
print(f"Negative Profit (loss-making rows): {(df['Profit'] < 0).sum()}")

# 6. Text consistency checks (whitespace / unique values)
print("\n=== 6. TEXT CONSISTENCY CHECKS ===")
for col in ["Region", "Category", "Sub-Category", "Segment", "Ship Mode", "Country"]:
    unique_vals = sorted(df[col].dropna().unique().tolist())
    # Check if any value has leading or trailing spaces
    has_spaces = (df[col].astype(str) != df[col].astype(str).str.strip()).sum()
    print(f"{col} ({len(unique_vals)} unique, {has_spaces} with extra spaces): {unique_vals}")

# 7. Baseline KPI numbers (raw dataset)
print("\n=== 7. BASELINE KPI SUMMARY (RAW DATA) ===")
total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()
profit_margin = (total_profit / total_sales) * 100
order_count = df["Order ID"].nunique()
aov = total_sales / order_count

# Month-over-Month (MoM) Sales Growth %
df_temp = df.copy()
df_temp["Order_Month"] = order_dt.dt.to_period("M")
monthly_sales = df_temp.groupby("Order_Month")["Sales"].sum().sort_index()
mom_growth = monthly_sales.pct_change() * 100

print(f"Total Sales:        ${total_sales:,.2f}")
print(f"Total Profit:       ${total_profit:,.2f}")
print(f"Profit Margin %:    {profit_margin:.2f}%")
print(f"Order Count:        {order_count:,}")
print(f"Average Order Val:  ${aov:,.2f}")
print(f"Total Months:       {len(monthly_sales)}")
print(f"Latest Month ({monthly_sales.index[-1]}): Sales=${monthly_sales.iloc[-1]:,.2f}, MoM Growth={mom_growth.iloc[-1]:.2f}%")
print(f"Average MoM Growth: {mom_growth.mean():.2f}%")

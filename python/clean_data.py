"""
Phase 2: Data Cleaning Script
-----------------------------
Reads data/Sample-Superstore.csv, applies data quality rules, logs the
exact number of rows affected by each rule, adds derived columns, and
saves data_clean/superstore_clean.csv plus docs/data_quality_report.md.
"""

import os
import pandas as pd

RAW_PATH = "data/Sample-Superstore.csv"
CLEAN_PATH = "data_clean/superstore_clean.csv"
REPORT_PATH = "docs/data_quality_report.md"


def main():
    # 1. Load raw data (read Postal Code as string so leading zeros are not lost)
    df = pd.read_csv(RAW_PATH, encoding="windows-1252", dtype={"Postal Code": str})

    rows_before = len(df)
    sales_before = df["Sales"].sum()
    audit_log = []

    # Rule 1: Remove exact duplicate rows and duplicate Row IDs
    exact_dups = int(df.duplicated().sum())
    if exact_dups > 0:
        df = df.drop_duplicates()
    audit_log.append(("Exact duplicate rows removed", exact_dups, "Checked all 21 columns"))

    row_id_dups = int(df["Row ID"].duplicated().sum())
    if row_id_dups > 0:
        df = df.drop_duplicates(subset=["Row ID"], keep="first")
    audit_log.append(("Duplicate Row IDs removed", row_id_dups, "Row ID is the unique line-item key"))

    # Rule 2: Remove rows with missing (null) values in any column
    null_rows = int(df.isnull().any(axis=1).sum())
    if null_rows > 0:
        df = df.dropna()
    audit_log.append(("Rows with null values removed", null_rows, "Checked all columns for missing values"))

    # Rule 3: Parse Order Date and Ship Date; drop rows with invalid dates
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")
    invalid_dates = int((df["Order Date"].isnull() | df["Ship Date"].isnull()).sum())
    if invalid_dates > 0:
        df = df.dropna(subset=["Order Date", "Ship Date"])
    audit_log.append(("Rows with unparseable dates removed", invalid_dates, "Parsed Order Date and Ship Date"))

    # Rule 4: Remove rows where Ship Date is earlier than Order Date
    ship_before_order = int((df["Ship Date"] < df["Order Date"]).sum())
    if ship_before_order > 0:
        df = df[df["Ship Date"] >= df["Order Date"]]
    audit_log.append(("Rows with Ship Date < Order Date removed", ship_before_order, "Validated shipping timeline"))

    # Rule 5: Remove rows with zero or negative Sales
    non_positive_sales = int((df["Sales"] <= 0).sum())
    if non_positive_sales > 0:
        df = df[df["Sales"] > 0]
    audit_log.append(("Rows with Sales <= 0 removed", non_positive_sales, "Sales must be strictly positive"))

    # Rule 6: Trim whitespace and standardize text case on categorical columns
    text_cols = ["Region", "Category", "Sub-Category", "Segment", "Ship Mode", "Country"]
    text_changed = 0
    for col in text_cols:
        cleaned_col = df[col].astype(str).str.strip().str.title()
        text_changed += int((df[col].astype(str) != cleaned_col).sum())
        df[col] = cleaned_col
    audit_log.append(("Text values trimmed/standardized", text_changed, f"Standardized {', '.join(text_cols)}"))

    # Rule 7: Zero-pad Postal Code to 5 characters
    df["Postal Code"] = df["Postal Code"].astype(str).str.strip()
    short_zips = int((df["Postal Code"].str.len() < 5).sum())
    df["Postal Code"] = df["Postal Code"].str.zfill(5)
    audit_log.append(("Postal Codes zero-padded to 5 digits", short_zips, "Preserved leading zeros for East Coast ZIPs"))

    # Rule 8: Inspect duplicate (Order ID, Product ID) pairs (keep distinct line items)
    dup_order_prod = df[df.duplicated(subset=["Order ID", "Product ID"], keep=False)]
    dup_pair_count = int(df.duplicated(subset=["Order ID", "Product ID"]).sum())
    audit_log.append((
        "Duplicate (Order ID, Product ID) pairs retained",
        dup_pair_count,
        f"{len(dup_order_prod)} total lines involved; 7 pairs differ in Quantity/Sales/Profit, 1 pair has identical metrics with unique Row IDs",
    ))

    # Rule 9: Check negative-profit rows (kept intentionally)
    neg_profit_rows = int((df["Profit"] < 0).sum())
    audit_log.append((
        "Negative-profit rows retained",
        neg_profit_rows,
        "Valid loss-making sales (e.g. heavy discounts); kept for profitability analysis",
    ))

    # Add derived columns
    df["Order Year"] = df["Order Date"].dt.year
    df["Order Month"] = df["Order Date"].dt.month
    df["Order Month Name"] = df["Order Date"].dt.month_name()
    df["Ship Days"] = (df["Ship Date"] - df["Order Date"]).dt.days
    df["Profit Margin %"] = ((df["Profit"] / df["Sales"]) * 100).round(2)

    # Format dates as ISO strings (YYYY-MM-DD) for clean CSV & Oracle loading
    df["Order Date"] = df["Order Date"].dt.strftime("%Y-%m-%d")
    df["Ship Date"] = df["Ship Date"].dt.strftime("%Y-%m-%d")

    rows_after = len(df)
    sales_after = df["Sales"].sum()

    # Save cleaned CSV
    os.makedirs(os.path.dirname(CLEAN_PATH), exist_ok=True)
    df.to_csv(CLEAN_PATH, index=False, encoding="utf-8")

    # Print summary to console
    print("=== DATA CLEANING SUMMARY ===")
    print(f"Rows before: {rows_before:,} | Rows after: {rows_after:,}")
    print(f"Total Sales before: ${sales_before:,.2f} | Total Sales after: ${sales_after:,.2f}")
    print("\nRules Applied:")
    for rule, count, note in audit_log:
        print(f"- {rule}: {count} ({note})")

    # Write Data Quality Report
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("# Data Quality Report\n\n")
        f.write("## 1. Before vs. After Summary\n\n")
        f.write("| Metric | Before Cleaning | After Cleaning | Difference |\n")
        f.write("|--------|----------------|----------------|------------|\n")
        f.write(f"| **Row Count** | {rows_before:,} | {rows_after:,} | {rows_after - rows_before:,} |\n")
        f.write(f"| **Total Sales** | ${sales_before:,.2f} | ${sales_after:,.2f} | ${sales_after - sales_before:,.2f} |\n")
        f.write(f"| **Columns** | 21 | {len(df.columns)} | +{len(df.columns) - 21} derived |\n\n")

        f.write("## 2. Cleaning & Validation Rules Applied\n\n")
        f.write("| Rule | Rows Affected | Action / Notes |\n")
        f.write("|------|---------------|----------------|\n")
        for rule, count, note in audit_log:
            f.write(f"| {rule} | {count:,} | {note} |\n")

        f.write("\n## 3. Derived Columns Added\n\n")
        f.write("- `Order Year`: 4-digit year extracted from `Order Date`.\n")
        f.write("- `Order Month`: Month number (`1`–`12`) extracted from `Order Date`.\n")
        f.write("- `Order Month Name`: Full month name (e.g., `January`).\n")
        f.write("- `Ship Days`: Number of days between `Order Date` and `Ship Date`.\n")
        f.write("- `Profit Margin %`: `(Profit / Sales) * 100`, rounded to 2 decimal places.\n")


if __name__ == "__main__":
    main()

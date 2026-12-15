"""
Phase 4: Python vs. Oracle Reconciliation Script (python/reconcile.py)
----------------------------------------------------------------------
Compares data_clean/superstore_clean.csv (pandas) against Oracle FACT_SALES
and its views on:
  1. Row Count
  2. Total Sales (SUM(Sales))
  3. Total Profit (SUM(Profit))
  4. Distinct Order Count
  5. Top 10 Products by Sales
  6. Monthly Sales Trend (all 48 months)

Tolerance: <= 0.1% difference. Prints a PASS/FAIL table and saves
docs/reconciliation_report.md.
"""

import os
import pandas as pd
import oracledb
from dotenv import load_dotenv

CLEAN_CSV = "data_clean/superstore_clean.csv"
REPORT_PATH = "docs/reconciliation_report.md"
TOLERANCE_PCT = 0.1  # 0.1% maximum allowed difference


def pct_diff(val_a, val_b):
    """Return absolute percentage difference between two numbers."""
    if val_a == 0 and val_b == 0:
        return 0.0
    if val_a == 0:
        return 100.0
    return abs(val_a - val_b) / abs(val_a) * 100.0


def main():
    # 1. Load clean CSV in pandas
    df = pd.read_csv(CLEAN_CSV, dtype={"Postal Code": str})
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["YEAR_MONTH"] = df["Order Date"].dt.strftime("%Y-%m")

    pd_rows = len(df)
    pd_sales = round(float(df["Sales"].sum()), 2)
    pd_profit = round(float(df["Profit"].sum()), 2)
    pd_orders = int(df["Order ID"].nunique())

    pd_top10 = (
        df.groupby(["Product ID", "Product Name"], as_index=False)["Sales"]
        .sum()
        .sort_values("Sales", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )
    pd_top10["Sales"] = pd_top10["Sales"].round(2)

    pd_monthly = (
        df.groupby("YEAR_MONTH", as_index=False)["Sales"]
        .sum()
        .sort_values("YEAR_MONTH")
        .reset_index(drop=True)
    )
    pd_monthly["Sales"] = pd_monthly["Sales"].round(2)

    # 2. Query Oracle using .env credentials
    load_dotenv(".env")
    conn = oracledb.connect(
        user=os.getenv("ORACLE_USER"),
        password=os.getenv("ORACLE_PASSWORD"),
        dsn=os.getenv("ORACLE_DSN"),
    )
    cur = conn.cursor()

    try:
        # Scalar metrics from FACT_SALES
        cur.execute(
            """
            SELECT
                COUNT(*),
                ROUND(SUM(SALES), 2),
                ROUND(SUM(PROFIT), 2),
                COUNT(DISTINCT ORDER_ID)
            FROM FACT_SALES
            """
        )
        ora_rows, ora_sales, ora_profit, ora_orders = cur.fetchone()
        ora_rows = int(ora_rows)
        ora_sales = float(ora_sales)
        ora_profit = float(ora_profit)
        ora_orders = int(ora_orders)

        # Top 10 products from vw_top_products
        cur.execute(
            """
            SELECT PRODUCT_ID, PRODUCT_NAME, TOTAL_SALES
            FROM vw_top_products
            ORDER BY TOTAL_SALES DESC
            """
        )
        ora_top10 = pd.DataFrame(
            cur.fetchall(), columns=["Product ID", "Product Name", "Oracle Sales"]
        )
        ora_top10["Oracle Sales"] = ora_top10["Oracle Sales"].astype(float).round(2)

        # Monthly trend from vw_monthly_trend
        cur.execute(
            """
            SELECT YEAR_MONTH, MONTHLY_SALES
            FROM vw_monthly_trend
            ORDER BY YEAR_MONTH
            """
        )
        ora_monthly = pd.DataFrame(
            cur.fetchall(), columns=["YEAR_MONTH", "Oracle Sales"]
        )
        ora_monthly["Oracle Sales"] = ora_monthly["Oracle Sales"].astype(float).round(2)

    finally:
        cur.close()
        conn.close()

    # 3. Compare Top 10 Products
    top10_cmp = pd_top10.rename(columns={"Sales": "Pandas Sales"}).merge(
        ora_top10, on=["Product ID", "Product Name"], how="outer"
    )
    top10_cmp["Diff %"] = top10_cmp.apply(
        lambda r: pct_diff(r["Pandas Sales"], r["Oracle Sales"])
        if pd.notnull(r["Pandas Sales"]) and pd.notnull(r["Oracle Sales"])
        else 100.0,
        axis=1,
    )
    top10_max_diff = float(top10_cmp["Diff %"].max())
    top10_pass = len(top10_cmp) == 10 and top10_max_diff <= TOLERANCE_PCT

    # 4. Compare Monthly Sales Trend (all 48 months)
    monthly_cmp = pd_monthly.rename(columns={"Sales": "Pandas Sales"}).merge(
        ora_monthly, on="YEAR_MONTH", how="outer"
    )
    monthly_cmp["Diff %"] = monthly_cmp.apply(
        lambda r: pct_diff(r["Pandas Sales"], r["Oracle Sales"])
        if pd.notnull(r["Pandas Sales"]) and pd.notnull(r["Oracle Sales"])
        else 100.0,
        axis=1,
    )
    monthly_max_diff = float(monthly_cmp["Diff %"].max())
    monthly_pass = len(monthly_cmp) == len(pd_monthly) and monthly_max_diff <= TOLERANCE_PCT

    # 5. Build summary PASS/FAIL table
    checks = [
        ("Row Count", f"{pd_rows:,}", f"{ora_rows:,}", pct_diff(pd_rows, ora_rows)),
        ("Total Sales ($)", f"${pd_sales:,.2f}", f"${ora_sales:,.2f}", pct_diff(pd_sales, ora_sales)),
        ("Total Profit ($)", f"${pd_profit:,.2f}", f"${ora_profit:,.2f}", pct_diff(pd_profit, ora_profit)),
        ("Distinct Orders", f"{pd_orders:,}", f"{ora_orders:,}", pct_diff(pd_orders, ora_orders)),
        ("Top 10 Products", "10 products", f"{len(ora_top10)} products", top10_max_diff),
        ("Monthly Sales Trend", f"{len(pd_monthly)} months", f"{len(ora_monthly)} months", monthly_max_diff),
    ]

    results = []
    for name, pd_val, ora_val, diff in checks:
        status = "PASS" if diff <= TOLERANCE_PCT else "FAIL"
        results.append((name, pd_val, ora_val, f"{diff:.4f}%", status))

    # Print PASS/FAIL table to console
    print("=== RECONCILIATION SUMMARY (PANDAS vs ORACLE) ===")
    print(f"{'Check':<22} {'Pandas':<18} {'Oracle':<18} {'Max Diff %':<12} {'Status'}")
    print("-" * 78)
    for name, pd_val, ora_val, diff_str, status in results:
        print(f"{name:<22} {pd_val:<18} {ora_val:<18} {diff_str:<12} {status}")

    # 6. Write docs/reconciliation_report.md
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("# Reconciliation Report: Pandas vs. Oracle\n\n")
        f.write(f"**Tolerance threshold:** `{TOLERANCE_PCT}%` maximum allowed difference.\n\n")
        f.write("## 1. Summary PASS/FAIL Table\n\n")
        f.write("| Check | Pandas (Clean CSV) | Oracle (`FACT_SALES` / Views) | Max Diff % | Status |\n")
        f.write("|-------|--------------------|-------------------------------|------------|--------|\n")
        for name, pd_val, ora_val, diff_str, status in results:
            f.write(f"| {name} | {pd_val} | {ora_val} | {diff_str} | **{status}** |\n")

        f.write("\n## 2. Top 10 Products Comparison\n\n")
        f.write("| Rank | Product ID | Product Name | Pandas Sales | Oracle Sales | Diff % |\n")
        f.write("|------|------------|--------------|--------------|--------------|--------|\n")
        for idx, row in top10_cmp.sort_values("Pandas Sales", ascending=False).iterrows():
            f.write(
                f"| {idx + 1} | {row['Product ID']} | {row['Product Name']} | "
                f"${row['Pandas Sales']:,.2f} | ${row['Oracle Sales']:,.2f} | {row['Diff %']:.4f}% |\n"
            )

        f.write("\n## 3. Monthly Sales Trend Comparison\n\n")
        f.write(f"- **Months compared:** {len(monthly_cmp)} (from `{monthly_cmp['YEAR_MONTH'].min()}` to `{monthly_cmp['YEAR_MONTH'].max()}`)\n")
        f.write(f"- **Max monthly difference:** `{monthly_max_diff:.4f}%`\n")
        f.write(f"- **Status:** **{'PASS' if monthly_pass else 'FAIL'}**\n")

    print(f"\nSaved reconciliation report to {REPORT_PATH}")


if __name__ == "__main__":
    main()

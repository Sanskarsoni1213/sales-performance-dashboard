# Demo Video Script (5–6 Minutes)

**Target Duration:** ~5 minutes 30 seconds  
**Tip:** Keep Power BI Desktop, VS Code (showing `python/` and `sql/`), and your terminal open before recording.

---

## 0:00 – 0:45 | Introduction & Business Problem
- **Say:** "Hi, I'm MY FULL NAME, a 2nd-year B.Tech student, and this is my end-to-end **Sales Performance Dashboard** built with **Python (pandas)**, **Oracle AI Database 26ai Free**, and **Power BI**."
- **Show:** `README.md` or `docs/problem_statement.md`.
- **Say:** "We're analyzing 4 years of US retail transactions (`2014–2017`, `9,994` line items, `$2.30M` in sales). The challenge is that raw CSVs aren't clean or analytics-ready, and high sales don't always mean high profit—`1,871` rows actually lose money. My goal was to build a reproducible ETL, warehouse, reconciliation, and BI pipeline."

## 0:45 – 1:45 | Data Profiling & Python Cleaning
- **Show:** `python/profile_data.py`, `python/clean_data.py`, and `docs/data_quality_report.md`.
- **Say:** "In Phase 1, I profiled `Sample-Superstore.csv` with `windows-1252` encoding. In Phase 2, `clean_data.py` checked for nulls, duplicates, invalid dates, and negative sales—and logged every rule. Two real-world catches:
  1. **438 East Coast Postal Codes** were missing leading zeros, so I read `Postal Code` as a string and zero-padded to 5 digits.
  2. **1,871 negative-profit rows** were intentionally kept because they represent real discount-driven losses, not bad data.
  I also added 5 derived columns like `Ship Days` and `Profit Margin %`."

## 1:45 – 2:45 | Oracle Star Schema & SQL Analytics
- **Show:** `docs/er_diagram.md`, `sql/01_ddl.sql`, `sql/03_queries.sql`, `sql/04_views.sql`.
- **Say:** "In Phase 3, I designed a 5-table Star Schema in Oracle: `FACT_SALES` at the order-line grain (`ROW_ID` primary key) linked to `DIM_PRODUCT`, `DIM_CUSTOMER`, `DIM_GEOGRAPHY`, and `DIM_DATE`. Checking the data first saved us from two bugs: 32 `Product ID`s had multiple names, so `DIM_PRODUCT` uses a surrogate key; and 780 customers ordered from multiple locations, so geography is its own dimension. I loaded all tables via `python-oracledb` reading credentials from `.env`, then wrote analytical queries using `RANK()`, running `SUM()`, and `LAG()`, plus 4 Power BI views."

## 2:45 – 3:30 | Automated Reconciliation
- **Show:** `python/reconcile.py` and `docs/reconciliation_report.md` (or run `python python/reconcile.py` live).
- **Say:** "Before trusting any dashboard, Phase 4 runs `reconcile.py` to compare the clean CSV in pandas against Oracle `FACT_SALES` and the views. Every check—`9,994` rows, `$2,297,200.86` sales, `$286,397.02` profit, `5,009` orders, Top 10 products, and all 48 months—passed with `0.0000%` difference."

## 3:30 – 5:00 | Power BI Dashboard Walkthrough
- **Show:** Power BI Desktop (Page 1 → Page 2 → Page 3).
- **Say:**
  - **Page 1 (Executive Summary):** "Here are our 6 KPI cards matching the exact reconciled totals, the 48-month sales and profit trend, regional breakdown, and Top 10 products. Notice how synced slicers for Region, Category, and Year filter all 3 pages."
  - **Page 2 (Product & Category):** "Drilling down from Category → Sub-Category → Product shows Furniture has only a `2.49%` margin, dragged down by Tables (`-$17.7K` loss). The Discount vs. Profit chart proves why: discounts above `20%` generate `-$135.4K` in losses."
  - **Page 3 (Regional & Customer):** "West leads with `$725K` sales and `14.94%` margin, while Central lags at `7.92%`. Home Office has the highest margin at `14.03%`."

## 5:00 – 5:30 | Wrap-Up & Key Recommendations
- **Say:** "To recap, capping discounts at 20%, fixing Table/Bookcase pricing, and targeting Q4 peak inventory can directly lift profit margins. Thank you for watching!"

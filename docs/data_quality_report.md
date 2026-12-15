# Data Quality Report

## 1. Before vs. After Summary

| Metric | Before Cleaning | After Cleaning | Difference |
|--------|----------------|----------------|------------|
| **Row Count** | 9,994 | 9,994 | 0 |
| **Total Sales** | $2,297,200.86 | $2,297,200.86 | $0.00 |
| **Columns** | 21 | 26 | +5 derived |

## 2. Cleaning & Validation Rules Applied

| Rule | Rows Affected | Action / Notes |
|------|---------------|----------------|
| Exact duplicate rows removed | 0 | Checked all 21 columns |
| Duplicate Row IDs removed | 0 | Row ID is the unique line-item key |
| Rows with null values removed | 0 | Checked all columns for missing values |
| Rows with unparseable dates removed | 0 | Parsed Order Date and Ship Date |
| Rows with Ship Date < Order Date removed | 0 | Validated shipping timeline |
| Rows with Sales <= 0 removed | 0 | Sales must be strictly positive |
| Text values trimmed/standardized | 0 | Standardized Region, Category, Sub-Category, Segment, Ship Mode, Country |
| Postal Codes zero-padded to 5 digits | 438 | Preserved leading zeros for East Coast ZIPs |
| Duplicate (Order ID, Product ID) pairs retained | 8 | 16 total lines involved; 7 pairs differ in Quantity/Sales/Profit, 1 pair has identical metrics with unique Row IDs |
| Negative-profit rows retained | 1,871 | Valid loss-making sales (e.g. heavy discounts); kept for profitability analysis |

## 3. Derived Columns Added

- `Order Year`: 4-digit year extracted from `Order Date`.
- `Order Month`: Month number (`1`–`12`) extracted from `Order Date`.
- `Order Month Name`: Full month name (e.g., `January`).
- `Ship Days`: Number of days between `Order Date` and `Ship Date`.
- `Profit Margin %`: `(Profit / Sales) * 100`, rounded to 2 decimal places.

# Viva & Interview Notes (`docs/viva_notes.md`)

Quick, clear answers to likely evaluator questions.

---

### 1. Why did you use a Star Schema instead of loading one flat table into Power BI?
- A Star Schema separates **measures/events** (`FACT_SALES`) from **descriptive attributes** (`DIM_PRODUCT`, `DIM_CUSTOMER`, `DIM_GEOGRAPHY`, `DIM_DATE`).
- It eliminates repeated text (like `Product Name` and `Customer Name` repeated 9,994 times), enforces referential integrity via foreign keys, makes Power BI DAX time intelligence (`DATEADD`, `SAMEPERIODLASTYEAR`) work cleanly with `DIM_DATE`, and scales easily if we add new fact tables (e.g., `FACT_RETURNS`) later.

### 2. Why did you keep the 1,871 negative-profit rows instead of deleting them?
- Negative profit in retail is **valid business data**, not a data error. Those rows represent real discounted or high-shipping-cost sales (e.g., Tables and >20% discounts). Deleting them would overstate `Total Profit` and hide the exact business problem management needs to fix.

### 3. Why did `DIM_PRODUCT` need a surrogate key (`PRODUCT_KEY`) instead of using `PRODUCT_ID` as the primary key?
- Data profiling showed that **32 `Product ID`s map to more than one `Product Name`** (`1,894` unique `(Product ID, Product Name)` pairs vs `1,862` `Product ID`s). Using `PRODUCT_ID` as a primary key would fail with a unique constraint error (`ORA-00001`), so `PRODUCT_KEY` is a surrogate primary key with `UNIQUE (PRODUCT_ID, PRODUCT_NAME)`.

### 4. Why is `DIM_GEOGRAPHY` separate from `DIM_CUSTOMER`?
- Checking the data showed **780 out of 793 customers** placed orders across multiple cities/states/ZIP codes, whereas `Segment` is 1:1 with `Customer ID`. Keeping `SEGMENT` in `DIM_CUSTOMER` and moving location to `DIM_GEOGRAPHY` (`632` rows) avoids customer duplication.

### 5. Why were 449 postal codes `< 10000` in profiling, but only 438 zero-padded in cleaning?
- In the raw CSV, **11 rows** (like `05408`) already had a 5-character string with a leading zero, and **438 rows** had 4 digits. Reading `Postal Code` as `int64` in Phase 1 stripped the leading zero from those 11 rows (`438 + 11 = 449`). Reading it as `str` in Phase 2 preserved the 11 rows and padded only the remaining **438**.

### 6. How did you reconcile Python and Oracle, and what was the result?
- `python/reconcile.py` compares `data_clean/superstore_clean.csv` (pandas) against Oracle `FACT_SALES` and the views across 6 checks: Row Count (`9,994`), Total Sales (`$2,297,200.86`), Total Profit (`$286,397.02`), Distinct Orders (`5,009`), Top 10 Products, and all 48 months of the Monthly Sales Trend. All 6 passed with **`0.0000%` difference** (well within the `0.1%` tolerance).

### 7. What does each SQL window function in `03_queries.sql` do?
- **`RANK() OVER (PARTITION BY CATEGORY ORDER BY SUM(SALES) DESC)`:** Ranks products from #1 downwards *inside each Category* separately.
- **`SUM(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`:** Computes a cumulative (running) total of sales from month 1 through month 48.
- **`LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH)`:** Fetches the previous month's sales onto the current row so we can calculate Month-over-Month (MoM) dollar change and growth %.

### 8. Why did you use `DIVIDE()` in Power BI DAX instead of `/`?
- `DIVIDE(numerator, denominator, 0)` safely handles division by zero (e.g., if a slicer combination has no sales) by returning `0` instead of `Infinity` or `NaN`.

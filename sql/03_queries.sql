-- ============================================================================
-- Phase 3: Analytical & Verification Queries (sql/03_queries.sql)
-- Target: Oracle XE (18c / 21c+)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Query 1: Top 10 Products by Total Sales
-- Plain English: Joins FACT_SALES with DIM_PRODUCT, sums up Sales, Profit,
-- and Quantity for each product, calculates Profit Margin %, and returns the
-- top 10 highest-selling products.
-- ----------------------------------------------------------------------------
SELECT
    p.PRODUCT_ID,
    p.PRODUCT_NAME,
    p.CATEGORY,
    p.SUB_CATEGORY,
    ROUND(SUM(f.SALES), 2) AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2) AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2) AS PROFIT_MARGIN_PCT,
    SUM(f.QUANTITY) AS TOTAL_QUANTITY
FROM FACT_SALES f
JOIN DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY p.PRODUCT_ID, p.PRODUCT_NAME, p.CATEGORY, p.SUB_CATEGORY
ORDER BY TOTAL_SALES DESC
FETCH FIRST 10 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- Query 2: Monthly Sales & Profit Trend
-- Plain English: Groups all sales by Year-Month using DIM_DATE so we can see
-- monthly revenue, profit, profit margin %, and distinct order counts over time.
-- ----------------------------------------------------------------------------
SELECT
    d.YEAR_MONTH,
    d.ORDER_YEAR,
    d.ORDER_MONTH,
    d.ORDER_MONTH_NAME,
    ROUND(SUM(f.SALES), 2) AS MONTHLY_SALES,
    ROUND(SUM(f.PROFIT), 2) AS MONTHLY_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2) AS PROFIT_MARGIN_PCT,
    COUNT(DISTINCT f.ORDER_ID) AS ORDER_COUNT
FROM FACT_SALES f
JOIN DIM_DATE d ON f.ORDER_DATE_KEY = d.DATE_KEY
GROUP BY d.YEAR_MONTH, d.ORDER_YEAR, d.ORDER_MONTH, d.ORDER_MONTH_NAME
ORDER BY d.YEAR_MONTH;

-- ----------------------------------------------------------------------------
-- Query 3: Sales & Profit by Region
-- Plain English: Summarizes total sales, total profit, profit margin %, and
-- unique orders for each of the 4 US regions using DIM_GEOGRAPHY.
-- ----------------------------------------------------------------------------
SELECT
    g.REGION,
    ROUND(SUM(f.SALES), 2) AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2) AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2) AS PROFIT_MARGIN_PCT,
    COUNT(DISTINCT f.ORDER_ID) AS ORDER_COUNT
FROM FACT_SALES f
JOIN DIM_GEOGRAPHY g ON f.GEOGRAPHY_KEY = g.GEOGRAPHY_KEY
GROUP BY g.REGION
ORDER BY TOTAL_SALES DESC;

-- ----------------------------------------------------------------------------
-- Query 4: Category & Sub-Category Summary
-- Plain English: Breaks down sales, profit, margin %, and units sold across
-- every Category and Sub-Category to spot high-performing and loss-making lines.
-- ----------------------------------------------------------------------------
SELECT
    p.CATEGORY,
    p.SUB_CATEGORY,
    ROUND(SUM(f.SALES), 2) AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2) AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2) AS PROFIT_MARGIN_PCT,
    SUM(f.QUANTITY) AS TOTAL_QUANTITY
FROM FACT_SALES f
JOIN DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY p.CATEGORY, p.SUB_CATEGORY
ORDER BY p.CATEGORY, TOTAL_SALES DESC;

-- ----------------------------------------------------------------------------
-- Query 5 (Window Function): RANK of Products Within Each Category
-- Plain English: Uses RANK() OVER (PARTITION BY CATEGORY ...) to rank products
-- from #1 downwards inside each Category based on their total sales.
-- Here we show the top 5 ranked products per Category.
-- ----------------------------------------------------------------------------
WITH product_sales AS (
    SELECT
        p.CATEGORY,
        p.PRODUCT_ID,
        p.PRODUCT_NAME,
        ROUND(SUM(f.SALES), 2) AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 2) AS TOTAL_PROFIT,
        RANK() OVER (
            PARTITION BY p.CATEGORY
            ORDER BY SUM(f.SALES) DESC
        ) AS CATEGORY_SALES_RANK
    FROM FACT_SALES f
    JOIN DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
    GROUP BY p.CATEGORY, p.PRODUCT_ID, p.PRODUCT_NAME
)
SELECT *
FROM product_sales
WHERE CATEGORY_SALES_RANK <= 5
ORDER BY CATEGORY, CATEGORY_SALES_RANK;

-- ----------------------------------------------------------------------------
-- Query 6 (Window Function): Running Total of Monthly Sales
-- Plain English: First computes monthly sales, then uses SUM() OVER (ORDER BY
-- YEAR_MONTH) to calculate the cumulative (running) sales total from month 1
-- through month 48.
-- ----------------------------------------------------------------------------
WITH monthly_totals AS (
    SELECT
        d.YEAR_MONTH,
        ROUND(SUM(f.SALES), 2) AS MONTHLY_SALES
    FROM FACT_SALES f
    JOIN DIM_DATE d ON f.ORDER_DATE_KEY = d.DATE_KEY
    GROUP BY d.YEAR_MONTH
)
SELECT
    YEAR_MONTH,
    MONTHLY_SALES,
    ROUND(
        SUM(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),
        2
    ) AS RUNNING_TOTAL_SALES
FROM monthly_totals
ORDER BY YEAR_MONTH;

-- ----------------------------------------------------------------------------
-- Query 7 (Window Function): LAG for Month-over-Month (MoM) Sales Change
-- Plain English: Uses LAG() to look at the previous month's sales on the same
-- row, then calculates the dollar change and percentage MoM growth.
-- ----------------------------------------------------------------------------
WITH monthly_totals AS (
    SELECT
        d.YEAR_MONTH,
        ROUND(SUM(f.SALES), 2) AS MONTHLY_SALES
    FROM FACT_SALES f
    JOIN DIM_DATE d ON f.ORDER_DATE_KEY = d.DATE_KEY
    GROUP BY d.YEAR_MONTH
)
SELECT
    YEAR_MONTH,
    MONTHLY_SALES,
    LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH) AS PREV_MONTH_SALES,
    ROUND(
        MONTHLY_SALES - LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH),
        2
    ) AS MOM_CHANGE_USD,
    ROUND(
        ((MONTHLY_SALES - LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH))
         / NULLIF(LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH), 0)) * 100,
        2
    ) AS MOM_GROWTH_PCT
FROM monthly_totals
ORDER BY YEAR_MONTH;

-- ----------------------------------------------------------------------------
-- Query 8: Verification Query Set (Row Counts & Total Sales Reconciliation)
-- Plain English: Checks row counts across all 5 star-schema tables and verifies
-- that SUM(SALES) in FACT_SALES equals $2,297,200.86 (matching the clean CSV).
-- ----------------------------------------------------------------------------
SELECT 'DIM_PRODUCT'   AS TABLE_NAME, COUNT(*) AS ROW_COUNT FROM DIM_PRODUCT
UNION ALL
SELECT 'DIM_CUSTOMER'  AS TABLE_NAME, COUNT(*) AS ROW_COUNT FROM DIM_CUSTOMER
UNION ALL
SELECT 'DIM_GEOGRAPHY' AS TABLE_NAME, COUNT(*) AS ROW_COUNT FROM DIM_GEOGRAPHY
UNION ALL
SELECT 'DIM_DATE'      AS TABLE_NAME, COUNT(*) AS ROW_COUNT FROM DIM_DATE
UNION ALL
SELECT 'FACT_SALES'    AS TABLE_NAME, COUNT(*) AS ROW_COUNT FROM FACT_SALES;

SELECT
    COUNT(*)                  AS FACT_ROW_COUNT,
    COUNT(DISTINCT ORDER_ID)  AS DISTINCT_ORDERS,
    ROUND(SUM(SALES), 2)      AS TOTAL_SALES,
    ROUND(SUM(PROFIT), 2)     AS TOTAL_PROFIT
FROM FACT_SALES;

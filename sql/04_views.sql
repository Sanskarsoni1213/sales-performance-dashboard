-- ============================================================================
-- Phase 3: Power BI Views (sql/04_views.sql)
-- Target: Oracle XE (18c / 21c+)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- View 1: vw_kpi_summary
-- Plain English: Single-row executive summary of all core KPIs (Total Sales,
-- Total Profit, Profit Margin %, Order Count, Average Order Value, Total Units).
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_kpi_summary AS
SELECT
    ROUND(SUM(SALES), 2)                                          AS TOTAL_SALES,
    ROUND(SUM(PROFIT), 2)                                         AS TOTAL_PROFIT,
    ROUND((SUM(PROFIT) / NULLIF(SUM(SALES), 0)) * 100, 2)         AS PROFIT_MARGIN_PCT,
    COUNT(DISTINCT ORDER_ID)                                      AS ORDER_COUNT,
    ROUND(SUM(SALES) / NULLIF(COUNT(DISTINCT ORDER_ID), 0), 2)    AS AVG_ORDER_VALUE,
    SUM(QUANTITY)                                                 AS TOTAL_QUANTITY,
    ROUND(AVG(SHIP_DAYS), 2)                                      AS AVG_SHIP_DAYS
FROM FACT_SALES;

-- ----------------------------------------------------------------------------
-- View 2: vw_monthly_trend
-- Plain English: Monthly sales, profit, margin %, order count, and MoM growth %
-- ordered chronologically for Power BI line and combo charts.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_monthly_trend AS
WITH monthly_base AS (
    SELECT
        d.YEAR_MONTH,
        d.ORDER_YEAR,
        d.ORDER_MONTH,
        d.ORDER_MONTH_NAME,
        ROUND(SUM(f.SALES), 2)  AS MONTHLY_SALES,
        ROUND(SUM(f.PROFIT), 2) AS MONTHLY_PROFIT,
        COUNT(DISTINCT f.ORDER_ID) AS ORDER_COUNT
    FROM FACT_SALES f
    JOIN DIM_DATE d ON f.ORDER_DATE_KEY = d.DATE_KEY
    GROUP BY d.YEAR_MONTH, d.ORDER_YEAR, d.ORDER_MONTH, d.ORDER_MONTH_NAME
)
SELECT
    YEAR_MONTH,
    ORDER_YEAR,
    ORDER_MONTH,
    ORDER_MONTH_NAME,
    MONTHLY_SALES,
    MONTHLY_PROFIT,
    ROUND((MONTHLY_PROFIT / NULLIF(MONTHLY_SALES, 0)) * 100, 2) AS PROFIT_MARGIN_PCT,
    ORDER_COUNT,
    LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH) AS PREV_MONTH_SALES,
    ROUND(
        ((MONTHLY_SALES - LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH))
         / NULLIF(LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH), 0)) * 100,
        2
    ) AS MOM_GROWTH_PCT
FROM monthly_base;

-- ----------------------------------------------------------------------------
-- View 3: vw_regional_sales
-- Plain English: Aggregates sales, profit, margin %, and orders by Region and
-- State so Power BI can render both regional bar charts and US state maps.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_regional_sales AS
SELECT
    g.COUNTRY,
    g.REGION,
    g.STATE,
    ROUND(SUM(f.SALES), 2)  AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2) AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2) AS PROFIT_MARGIN_PCT,
    COUNT(DISTINCT f.ORDER_ID) AS ORDER_COUNT,
    SUM(f.QUANTITY) AS TOTAL_QUANTITY
FROM FACT_SALES f
JOIN DIM_GEOGRAPHY g ON f.GEOGRAPHY_KEY = g.GEOGRAPHY_KEY
GROUP BY g.COUNTRY, g.REGION, g.STATE;

-- ----------------------------------------------------------------------------
-- View 4: vw_top_products
-- Plain English: Ranks the top 10 products by total sales along with their
-- category, sub-category, total profit, and profit margin %.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_top_products AS
SELECT
    p.PRODUCT_ID,
    p.PRODUCT_NAME,
    p.CATEGORY,
    p.SUB_CATEGORY,
    ROUND(SUM(f.SALES), 2)  AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2) AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2) AS PROFIT_MARGIN_PCT,
    SUM(f.QUANTITY) AS TOTAL_QUANTITY
FROM FACT_SALES f
JOIN DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY p.PRODUCT_ID, p.PRODUCT_NAME, p.CATEGORY, p.SUB_CATEGORY
ORDER BY TOTAL_SALES DESC
FETCH FIRST 10 ROWS ONLY;

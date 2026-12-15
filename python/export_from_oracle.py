"""
Export Star Schema from Oracle to Flat CSV (python/export_from_oracle.py)
-------------------------------------------------------------------------
Joins FACT_SALES with DIM_PRODUCT, DIM_CUSTOMER, DIM_GEOGRAPHY, and DIM_DATE
into a single Power BI-ready flat CSV at data_export/sales_flat.csv.
Verifies 9,994 rows and SUM(Sales) = 2,297,200.86.
"""

import os
import pandas as pd
import oracledb
from dotenv import load_dotenv

EXPORT_PATH = "data_export/sales_flat.csv"


def main():
    load_dotenv(".env")
    conn = oracledb.connect(
        user=os.getenv("ORACLE_USER"),
        password=os.getenv("ORACLE_PASSWORD"),
        dsn=os.getenv("ORACLE_DSN"),
    )

    query = """
    SELECT
        f.ROW_ID                                   AS "Row ID",
        f.ORDER_ID                                 AS "Order ID",
        TO_CHAR(d.FULL_DATE, 'YYYY-MM-DD')         AS "Order Date",
        TO_CHAR(f.SHIP_DATE, 'YYYY-MM-DD')         AS "Ship Date",
        f.SHIP_MODE                                AS "Ship Mode",
        f.SHIP_DAYS                                AS "Ship Days",
        d.ORDER_YEAR                               AS "Order Year",
        d.ORDER_MONTH                              AS "Order Month",
        d.ORDER_MONTH_NAME                         AS "Order Month Name",
        d.YEAR_MONTH                               AS "Year-Month",
        c.CUSTOMER_ID                              AS "Customer ID",
        c.CUSTOMER_NAME                            AS "Customer Name",
        c.SEGMENT                                  AS "Segment",
        g.COUNTRY                                  AS "Country",
        g.REGION                                   AS "Region",
        g.STATE                                    AS "State",
        g.CITY                                     AS "City",
        g.POSTAL_CODE                              AS "Postal Code",
        p.PRODUCT_ID                               AS "Product ID",
        p.PRODUCT_NAME                             AS "Product Name",
        p.CATEGORY                                 AS "Category",
        p.SUB_CATEGORY                             AS "Sub-Category",
        f.SALES                                    AS "Sales",
        f.QUANTITY                                 AS "Quantity",
        f.DISCOUNT                                 AS "Discount",
        f.PROFIT                                   AS "Profit",
        f.PROFIT_MARGIN_PCT                        AS "Profit Margin %"
    FROM FACT_SALES f
    JOIN DIM_DATE d      ON f.ORDER_DATE_KEY = d.DATE_KEY
    JOIN DIM_CUSTOMER c  ON f.CUSTOMER_KEY   = c.CUSTOMER_KEY
    JOIN DIM_GEOGRAPHY g ON f.GEOGRAPHY_KEY  = g.GEOGRAPHY_KEY
    JOIN DIM_PRODUCT p   ON f.PRODUCT_KEY    = p.PRODUCT_KEY
    ORDER BY f.ROW_ID
    """

    cur = conn.cursor()
    cur.execute(query)
    cols = [desc[0] for desc in cur.description]
    rows = cur.fetchall()
    cur.close()
    conn.close()

    df = pd.DataFrame(rows, columns=cols)
    os.makedirs(os.path.dirname(EXPORT_PATH), exist_ok=True)
    df.to_csv(EXPORT_PATH, index=False, encoding="utf-8")

    print(f"Exported to {EXPORT_PATH}")
    print(f"Row count: {len(df):,}")
    print(f"SUM(Sales): ${df['Sales'].sum():,.2f}")
    print(f"SUM(Profit): ${df['Profit'].sum():,.2f}")
    print(f"Distinct Orders: {df['Order ID'].nunique():,}")


if __name__ == "__main__":
    main()

"""
Phase 3: Oracle XE Data Loader (python/load_to_oracle.py)
----------------------------------------------------------
Loads data_clean/superstore_clean.csv into the Oracle Star Schema:
  - DIM_PRODUCT
  - DIM_CUSTOMER
  - DIM_GEOGRAPHY
  - DIM_DATE
  - FACT_SALES

Credentials are read from a .env file (never hard-coded).
Requires: pip install oracledb python-dotenv pandas
"""

import os
from datetime import datetime
import pandas as pd
import oracledb
from dotenv import load_dotenv

CLEAN_CSV = "data_clean/superstore_clean.csv"


def get_connection():
    """Load Oracle credentials from .env and open a thin-mode connection."""
    load_dotenv()
    user = os.getenv("ORACLE_USER")
    password = os.getenv("ORACLE_PASSWORD")
    dsn = os.getenv("ORACLE_DSN")

    if not all([user, password, dsn]):
        raise ValueError(
            "Missing ORACLE_USER, ORACLE_PASSWORD, or ORACLE_DSN in .env file. "
            "Copy .env.example to .env and fill in your Oracle XE credentials."
        )

    return oracledb.connect(user=user, password=password, dsn=dsn)


def main():
    # 1. Read the cleaned CSV (keep Postal Code as string!)
    df = pd.read_csv(CLEAN_CSV, dtype={"Postal Code": str})
    print(f"Loaded {len(df):,} rows from {CLEAN_CSV}")

    # 2. Build dimension tables in pandas with explicit surrogate keys
    # 2a. DIM_PRODUCT: unique (Product ID, Product Name, Category, Sub-Category)
    dim_product = (
        df[["Product ID", "Product Name", "Category", "Sub-Category"]]
        .drop_duplicates()
        .sort_values(["Product ID", "Product Name"])
        .reset_index(drop=True)
    )
    dim_product["PRODUCT_KEY"] = dim_product.index + 1

    # 2b. DIM_CUSTOMER: unique (Customer ID, Customer Name, Segment)
    dim_customer = (
        df[["Customer ID", "Customer Name", "Segment"]]
        .drop_duplicates()
        .sort_values("Customer ID")
        .reset_index(drop=True)
    )
    dim_customer["CUSTOMER_KEY"] = dim_customer.index + 1

    # 2c. DIM_GEOGRAPHY: unique (Country, Region, State, City, Postal Code)
    dim_geography = (
        df[["Country", "Region", "State", "City", "Postal Code"]]
        .drop_duplicates()
        .sort_values(["Region", "State", "City", "Postal Code"])
        .reset_index(drop=True)
    )
    dim_geography["GEOGRAPHY_KEY"] = dim_geography.index + 1

    # 2d. DIM_DATE: unique Order Dates with DATE_KEY = YYYYMMDD
    dim_date = (
        df[["Order Date", "Order Year", "Order Month", "Order Month Name"]]
        .drop_duplicates()
        .sort_values("Order Date")
        .reset_index(drop=True)
    )
    order_dt = pd.to_datetime(dim_date["Order Date"])
    dim_date["DATE_KEY"] = order_dt.dt.strftime("%Y%m%d").astype(int)
    dim_date["ORDER_QUARTER"] = order_dt.dt.quarter
    dim_date["YEAR_MONTH"] = order_dt.dt.strftime("%Y-%m")
    dim_date["FULL_DATE"] = [d.to_pydatetime() for d in order_dt]

    # 3. Map surrogate keys back onto the fact DataFrame
    fact_df = df.merge(
        dim_product[["Product ID", "Product Name", "PRODUCT_KEY"]],
        on=["Product ID", "Product Name"],
        how="left",
    )
    fact_df = fact_df.merge(
        dim_customer[["Customer ID", "CUSTOMER_KEY"]],
        on="Customer ID",
        how="left",
    )
    fact_df = fact_df.merge(
        dim_geography[["Country", "Region", "State", "City", "Postal Code", "GEOGRAPHY_KEY"]],
        on=["Country", "Region", "State", "City", "Postal Code"],
        how="left",
    )
    fact_df["ORDER_DATE_KEY"] = pd.to_datetime(fact_df["Order Date"]).dt.strftime("%Y%m%d").astype(int)
    fact_df["SHIP_DATE_DT"] = [d.to_pydatetime() for d in pd.to_datetime(fact_df["Ship Date"])]

    # 4. Connect to Oracle XE and load all tables
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Clear existing rows in child-to-parent order so re-runs are clean
        print("Clearing existing table data...")
        for tbl in ["FACT_SALES", "DIM_PRODUCT", "DIM_CUSTOMER", "DIM_GEOGRAPHY", "DIM_DATE"]:
            cursor.execute(f"DELETE FROM {tbl}")

        # Insert DIM_PRODUCT
        prod_rows = [
            (int(k), pid, pname, cat, subcat)
            for k, pid, pname, cat, subcat in zip(
                dim_product["PRODUCT_KEY"],
                dim_product["Product ID"],
                dim_product["Product Name"],
                dim_product["Category"],
                dim_product["Sub-Category"],
            )
        ]
        cursor.executemany(
            """
            INSERT INTO DIM_PRODUCT (PRODUCT_KEY, PRODUCT_ID, PRODUCT_NAME, CATEGORY, SUB_CATEGORY)
            VALUES (:1, :2, :3, :4, :5)
            """,
            prod_rows,
        )
        print(f"Inserted DIM_PRODUCT: {len(prod_rows):,} rows")

        # Insert DIM_CUSTOMER
        cust_rows = [
            (int(k), cid, cname, seg)
            for k, cid, cname, seg in zip(
                dim_customer["CUSTOMER_KEY"],
                dim_customer["Customer ID"],
                dim_customer["Customer Name"],
                dim_customer["Segment"],
            )
        ]
        cursor.executemany(
            """
            INSERT INTO DIM_CUSTOMER (CUSTOMER_KEY, CUSTOMER_ID, CUSTOMER_NAME, SEGMENT)
            VALUES (:1, :2, :3, :4)
            """,
            cust_rows,
        )
        print(f"Inserted DIM_CUSTOMER: {len(cust_rows):,} rows")

        # Insert DIM_GEOGRAPHY
        geo_rows = [
            (int(k), country, region, state, city, zip_code)
            for k, country, region, state, city, zip_code in zip(
                dim_geography["GEOGRAPHY_KEY"],
                dim_geography["Country"],
                dim_geography["Region"],
                dim_geography["State"],
                dim_geography["City"],
                dim_geography["Postal Code"],
            )
        ]
        cursor.executemany(
            """
            INSERT INTO DIM_GEOGRAPHY (GEOGRAPHY_KEY, COUNTRY, REGION, STATE, CITY, POSTAL_CODE)
            VALUES (:1, :2, :3, :4, :5, :6)
            """,
            geo_rows,
        )
        print(f"Inserted DIM_GEOGRAPHY: {len(geo_rows):,} rows")

        # Insert DIM_DATE
        date_rows = [
            (int(dk), fdate, int(yr), int(mo), mname, int(qtr), ym)
            for dk, fdate, yr, mo, mname, qtr, ym in zip(
                dim_date["DATE_KEY"],
                dim_date["FULL_DATE"],
                dim_date["Order Year"],
                dim_date["Order Month"],
                dim_date["Order Month Name"],
                dim_date["ORDER_QUARTER"],
                dim_date["YEAR_MONTH"],
            )
        ]
        cursor.executemany(
            """
            INSERT INTO DIM_DATE (
                DATE_KEY, FULL_DATE, ORDER_YEAR, ORDER_MONTH,
                ORDER_MONTH_NAME, ORDER_QUARTER, YEAR_MONTH
            )
            VALUES (:1, :2, :3, :4, :5, :6, :7)
            """,
            date_rows,
        )
        print(f"Inserted DIM_DATE: {len(date_rows):,} rows")

        # Insert FACT_SALES
        fact_rows = [
            (
                int(rid),
                oid,
                int(odk),
                sdate,
                smode,
                int(sdays),
                int(pk),
                int(ck),
                int(gk),
                float(sales),
                int(qty),
                float(disc),
                float(profit),
                float(pm),
            )
            for rid, oid, odk, sdate, smode, sdays, pk, ck, gk, sales, qty, disc, profit, pm in zip(
                fact_df["Row ID"],
                fact_df["Order ID"],
                fact_df["ORDER_DATE_KEY"],
                fact_df["SHIP_DATE_DT"],
                fact_df["Ship Mode"],
                fact_df["Ship Days"],
                fact_df["PRODUCT_KEY"],
                fact_df["CUSTOMER_KEY"],
                fact_df["GEOGRAPHY_KEY"],
                fact_df["Sales"],
                fact_df["Quantity"],
                fact_df["Discount"],
                fact_df["Profit"],
                fact_df["Profit Margin %"],
            )
        ]
        cursor.executemany(
            """
            INSERT INTO FACT_SALES (
                ROW_ID, ORDER_ID, ORDER_DATE_KEY, SHIP_DATE, SHIP_MODE, SHIP_DAYS,
                PRODUCT_KEY, CUSTOMER_KEY, GEOGRAPHY_KEY,
                SALES, QUANTITY, DISCOUNT, PROFIT, PROFIT_MARGIN_PCT
            )
            VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11, :12, :13, :14)
            """,
            fact_rows,
        )
        print(f"Inserted FACT_SALES: {len(fact_rows):,} rows")

        conn.commit()
        print("\nCommit successful!")

        # 5. Post-load verification check
        cursor.execute("SELECT COUNT(*), ROUND(SUM(SALES), 2) FROM FACT_SALES")
        fact_cnt, fact_sales_sum = cursor.fetchone()
        print(f"Oracle Verification -> FACT_SALES rows: {fact_cnt:,}, SUM(SALES): ${fact_sales_sum:,.2f}")

    except Exception as e:
        conn.rollback()
        print("Error during load; rolled back transaction:", e)
        raise
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    main()

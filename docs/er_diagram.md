# Star Schema ER Diagram (`FACT_SALES`)

```mermaid
erDiagram
    DIM_PRODUCT ||--o{ FACT_SALES : "has"
    DIM_CUSTOMER ||--o{ FACT_SALES : "places"
    DIM_GEOGRAPHY ||--o{ FACT_SALES : "ships_to"
    DIM_DATE ||--o{ FACT_SALES : "ordered_on"

    FACT_SALES {
        NUMBER ROW_ID PK
        VARCHAR2 ORDER_ID
        NUMBER ORDER_DATE_KEY FK
        DATE SHIP_DATE
        VARCHAR2 SHIP_MODE
        NUMBER SHIP_DAYS
        NUMBER PRODUCT_KEY FK
        NUMBER CUSTOMER_KEY FK
        NUMBER GEOGRAPHY_KEY FK
        NUMBER SALES
        NUMBER QUANTITY
        NUMBER DISCOUNT
        NUMBER PROFIT
        NUMBER PROFIT_MARGIN_PCT
    }

    DIM_PRODUCT {
        NUMBER PRODUCT_KEY PK
        VARCHAR2 PRODUCT_ID UK
        VARCHAR2 PRODUCT_NAME UK
        VARCHAR2 CATEGORY
        VARCHAR2 SUB_CATEGORY
    }

    DIM_CUSTOMER {
        NUMBER CUSTOMER_KEY PK
        VARCHAR2 CUSTOMER_ID UK
        VARCHAR2 CUSTOMER_NAME
        VARCHAR2 SEGMENT
    }

    DIM_GEOGRAPHY {
        NUMBER GEOGRAPHY_KEY PK
        VARCHAR2 COUNTRY UK
        VARCHAR2 REGION UK
        VARCHAR2 STATE UK
        VARCHAR2 CITY UK
        VARCHAR2 POSTAL_CODE UK
    }

    DIM_DATE {
        NUMBER DATE_KEY PK
        DATE FULL_DATE UK
        NUMBER ORDER_YEAR
        NUMBER ORDER_MONTH
        VARCHAR2 ORDER_MONTH_NAME
        NUMBER ORDER_QUARTER
        VARCHAR2 YEAR_MONTH
    }
```

## Schema Design Decisions (Verified Against `superstore_clean.csv`)
1. **`FACT_SALES` Grain & Primary Key (`ROW_ID`):**
   - Each row is one order line item (`9,994` rows). `ROW_ID` is unique across all rows and serves as the primary key (important because `8` `(Order ID, Product ID)` pairs appear twice in the dataset).
   - `SHIP_MODE` (4 values) and `SHIP_DATE` / `SHIP_DAYS` are stored on `FACT_SALES` as transaction-level shipping attributes.
2. **`DIM_PRODUCT` Surrogate Key (`PRODUCT_KEY`):**
   - Profiling showed **32 `Product ID`s map to more than one `Product Name`** (`1,894` unique `(Product ID, Product Name)` pairs vs `1,862` `Product ID`s). Using `PRODUCT_KEY` as a surrogate primary key with `UNIQUE (PRODUCT_ID, PRODUCT_NAME)` avoids key collisions.
3. **`DIM_CUSTOMER` (`CUSTOMER_KEY`):**
   - `793` unique `Customer ID`s, each with **1 `Customer Name`** and **1 `Segment`** (`0` conflicts). `SEGMENT` lives cleanly in `DIM_CUSTOMER`.
4. **`DIM_GEOGRAPHY` (`GEOGRAPHY_KEY`):**
   - **780 out of 793 customers** order across multiple geographies, so geography cannot live inside `DIM_CUSTOMER`. `DIM_GEOGRAPHY` holds the **632** unique `(Country, Region, State, City, Postal Code)` combinations.
5. **`DIM_DATE` (`DATE_KEY`):**
   - Holds the **1,237** unique `Order Date`s (`YYYYMMDD` integer primary key) with year, month, month name, quarter, and `YYYY-MM` attributes for time-series queries and Power BI slicing.

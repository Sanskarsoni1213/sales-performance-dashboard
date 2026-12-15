# Oracle XE Setup Instructions

Follow these steps to run the Phase 3 SQL scripts and Python loader on **Oracle Database XE (18c / 21c+)**.

## 1. Install Python Dependencies
```powershell
pip install oracledb python-dotenv pandas
```
*(Note: `oracledb` runs in **Thin mode** by default, so you do **not** need to install Oracle Instant Client.)*

## 2. Create a Dedicated User in Oracle XE
Open **SQL*Plus** or **Oracle SQL Developer** as `SYS` / `SYSTEM` (connecting to the pluggable database `XEPDB1`) and run:

```sql
-- Connect to XEPDB1 (in SQL*Plus: ALTER SESSION SET CONTAINER = XEPDB1;)
CREATE USER superstore_user IDENTIFIED BY "YourStrongPassword123"
  DEFAULT TABLESPACE users
  TEMPORARY TABLESPACE temp
  QUOTA UNLIMITED ON users;

GRANT CREATE SESSION, CREATE TABLE, CREATE VIEW, CREATE SEQUENCE TO superstore_user;
```

## 3. Configure `.env`
Copy `.env.example` to `.env` in the project root and update the credentials:
```ini
ORACLE_USER=superstore_user
ORACLE_PASSWORD=YourStrongPassword123
ORACLE_DSN=localhost:1521/XEPDB1
```
*(Never commit `.env` to Git!)*

## 4. Create Tables & Load Data
1. Run `sql/01_ddl.sql` as `superstore_user` in SQL Developer or SQL*Plus to create the 5 star-schema tables (`DIM_PRODUCT`, `DIM_CUSTOMER`, `DIM_GEOGRAPHY`, `DIM_DATE`, `FACT_SALES`).
2. Run the Python loader from the project root:
   ```powershell
   python python/load_to_oracle.py
   ```
3. Run `sql/04_views.sql` to create the Power BI views (`vw_kpi_summary`, `vw_monthly_trend`, `vw_regional_sales`, `vw_top_products`).
4. Run `sql/03_queries.sql` to execute all analytical queries and verify that `FACT_SALES` has **9,994 rows** and **`SUM(SALES)` = `2,297,200.86`**.

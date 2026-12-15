> Optional extended version (3 pages, live Oracle connection). Not used in the final build. See powerbi/quick_build.md.

# Connecting Power BI Desktop to Oracle (`localhost:1521/FREEPDB1`)

## 1. Install the 64-Bit Oracle Client (ODAC / ODP.NET)
Power BI Desktop (64-bit) uses **ODP.NET** to talk to Oracle. If you haven't installed it yet:
1. Download **Oracle Data Access Components (ODAC) / ODP.NET 64-bit** (or **Oracle Instant Client + ODAC x64**) from the Oracle website.
2. Run the installer as Administrator (or use the `configure.bat` script if using the Xcopy package) and register ODP.NET in the Windows GAC.
3. **Restart Power BI Desktop** completely after installation so it detects the Oracle provider.

## 2. Connect to Oracle in Power BI Desktop
1. Open **Power BI Desktop** → **Home** → **Get data** → **More...**
2. Search for **Oracle database** → click **Connect**.
3. In the **Server** box, enter:
   ```text
   localhost:1521/FREEPDB1
   ```
4. Choose **Data Connectivity mode**: **Import** (recommended for fast DAX and full time-intelligence support). Click **OK**.
5. In the credentials prompt, select **Database** (on the left):
   - **User name:** `sales_user` (your `ORACLE_USER` from `.env`)
   - **Password:** your `ORACLE_PASSWORD` from `.env`
   - Click **Connect**.

## 3. Select Tables & Views to Import
In the **Navigator** window, expand `SALES_USER` and check:

### Star Schema Tables (Powering the interactive model & slicers)
- `FACT_SALES` (9,994 rows)
- `DIM_PRODUCT` (1,894 rows)
- `DIM_CUSTOMER` (793 rows)
- `DIM_GEOGRAPHY` (632 rows)
- `DIM_DATE` (1,237 rows)

### Pre-built Views (Optional — useful for quick validation)
- `VW_KPI_SUMMARY`
- `VW_MONTHLY_TREND`
- `VW_REGIONAL_SALES`
- `VW_TOP_PRODUCTS`

Click **Load** (no Power Query transformations are needed because `superstore_clean.csv` was already cleaned in Phase 2).

## 4. Set Up Model Relationships
Go to **Model view** (left sidebar) and verify/create these **Many-to-One (`*:1`)** relationships with **Single** cross-filter direction:

| Fact Table Column | Relationship | Dimension Table Column | Cardinality |
|---|---|---|---|
| `FACT_SALES[PRODUCT_KEY]` | → | `DIM_PRODUCT[PRODUCT_KEY]` | Many-to-One (`*:1`) |
| `FACT_SALES[CUSTOMER_KEY]` | → | `DIM_CUSTOMER[CUSTOMER_KEY]` | Many-to-One (`*:1`) |
| `FACT_SALES[GEOGRAPHY_KEY]` | → | `DIM_GEOGRAPHY[GEOGRAPHY_KEY]` | Many-to-One (`*:1`) |
| `FACT_SALES[ORDER_DATE_KEY]` | → | `DIM_DATE[DATE_KEY]` | Many-to-One (`*:1`) |

*(Leave the 4 `VW_*` views unlinked/hidden from Report view if you only use them for spot-checking.)*

## 5. Mark `DIM_DATE` as a Date Table
1. Select `DIM_DATE` in the **Data** pane.
2. Go to **Table tools** → **Mark as date table** → **Mark as date table**.
3. Choose `FULL_DATE` as the date column and click **OK**.
4. In **Data view**, select `DIM_DATE[ORDER_MONTH_NAME]` → **Column tools** → **Sort by column** → choose `ORDER_MONTH` (so months sort Jan–Dec instead of alphabetically).

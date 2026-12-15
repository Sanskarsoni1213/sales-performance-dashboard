# Power BI Quick Build Guide (30-Minute Single-Page Dashboard)

This guide builds a clean, 1-page **Sales Performance Dashboard** in **Power BI Desktop** using **`data_export/sales_flat.csv`** (exported from Oracle). Because all dimensions are already joined in `sales_flat.csv`, **no relationships and no separate Date table are required**.

---

## Step 1: Load `data_export/sales_flat.csv` (3 minutes)
1. Open **Power BI Desktop** → **Home** → **Get data** → **Text/CSV**.
2. Select `data_export/sales_flat.csv` → click **Load** (the table will be named `sales_flat`).
3. Verify in **Data view** that `Order Date` and `Ship Date` are Date types, `Sales` and `Profit` are Decimal Numbers, and `Postal Code` is Text.

---

## Step 2: Create the 5 Copy-Paste DAX Measures (5 minutes)
In **Data** pane, right-click `sales_flat` → **New measure** for each formula below:

```dax
Total Sales = SUM(sales_flat[Sales])
```
*(Format: Currency `$#,##0.00`)*

```dax
Total Profit = SUM(sales_flat[Profit])
```
*(Format: Currency `$#,##0.00`)*

```dax
Profit Margin % = DIVIDE([Total Profit], [Total Sales], 0)
```
*(Format: Percentage `0.00%`)*

```dax
Order Count = DISTINCTCOUNT(sales_flat[Order ID])
```
*(Format: Whole Number `#,##0`)*

```dax
Average Order Value = DIVIDE([Total Sales], [Order Count], 0)
```
*(Format: Currency `$#,##0.00`)*

---

## Step 3: Add 3 Slicers Across the Top (5 minutes)
Place 3 **Slicer** visuals side-by-side below the page title (`Sales Performance Dashboard`):

| Slicer | Visual Type | Field | Style |
|---|---|---|---|
| **Region** | Slicer | `sales_flat[Region]` | Dropdown or Horizontal Tile |
| **Category** | Slicer | `sales_flat[Category]` | Dropdown or Horizontal Tile |
| **Year** | Slicer | `sales_flat[Order Year]` | Horizontal Tile (`2014`, `2015`, `2016`, `2017`) |

---

## Step 4: Add the 5 KPI Cards (5 minutes)
Place 5 **Card** visuals in a row below the slicers:
1. **Total Sales** → `sales_flat[Total Sales]`
2. **Total Profit** → `sales_flat[Total Profit]`
3. **Profit Margin %** → `sales_flat[Profit Margin %]`
4. **Order Count** → `sales_flat[Order Count]`
5. **Average Order Value** → `sales_flat[Average Order Value]`

---

## Step 5: Add the 3 Core Charts (10 minutes)

| Visual Title | Chart Type | Axis / Y-axis | Values / X-axis | Filter / Sort |
|---|---|---|---|---|
| **Monthly Sales Trend** | **Line chart** | **X-axis:** `sales_flat[Year-Month]` | **Y-axis:** `sales_flat[Total Sales]` | Sort X-axis ascending by `Year-Month` |
| **Sales by Region** | **Clustered bar chart** | **Y-axis:** `sales_flat[Region]` | **X-axis:** `sales_flat[Total Sales]` | Add `sales_flat[Profit Margin %]` to **Tooltips** |
| **Top 10 Products by Sales** | **Clustered bar chart** | **Y-axis:** `sales_flat[Product Name]` | **X-axis:** `sales_flat[Total Sales]` | In **Filters** pane on `Product Name`: **Filter type = Top N → Top 10** by `sales_flat[Total Sales]` |

---

## Step 6: Verify Totals & Save (2 minutes)
With **no slicers selected**, check that your KPI cards show:
- **Total Sales:** `$2,297,200.86` (or `$2.30M` if Display Units = Auto; set **Display units = None** to see exact cents)
- **Total Profit:** `$286,397.02`
- **Profit Margin %:** `12.47%`
- **Order Count:** `5,009`
- **Average Order Value:** `$458.61`

Save the file as `powerbi/Sales_Performance_Dashboard.pbix` and export a screenshot to `docs/screenshots/dashboard.png`.

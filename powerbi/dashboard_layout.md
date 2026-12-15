> Optional extended version (3 pages, live Oracle connection). Not used in the final build. See powerbi/quick_build.md.

# Power BI Dashboard Layout Guide (`powerbi/dashboard_layout.md`)

## 1. Theme & Color Palette Suggestion
Use a clean, executive-friendly palette (**View → Themes → Customize current theme**):
- **Canvas Background:** `#F4F6F9` (Light Cool Gray) with White (`#FFFFFF`) cards and subtle rounded corners (`8px`).
- **Primary Brand / Sales:** `#1B365D` (Deep Navy)
- **Secondary / Profit (Positive):** `#008080` (Teal)
- **Alert / Negative Profit:** `#D64550` (Coral Red — use for conditional formatting when Profit < 0)
- **Accent / Neutral:** `#5B7C99` (Slate Blue) and `#6C757D` (Muted Gray for labels)
- **Font:** `Segoe UI` (Title `14pt Bold`, KPI Card Callout `24pt Bold`, Category Labels `10pt`)

---

## 2. Global Slicers (Synced Across All 3 Pages)
Place a horizontal slicer bar at the top of **Page 1**, then go to **View → Sync slicers** and check **Sync** and **Visible** for all 3 pages:

| Slicer | Visual Type | Field | Style |
|---|---|---|---|
| **Region** | Slicer | `DIM_GEOGRAPHY[REGION]` | Dropdown or Horizontal Tile |
| **Category** | Slicer | `DIM_PRODUCT[CATEGORY]` | Dropdown or Horizontal Tile |
| **Year** | Slicer | `DIM_DATE[ORDER_YEAR]` | Horizontal Tile (`2014`, `2015`, `2016`, `2017`) |
| **Segment** *(optional 4th)* | Slicer | `DIM_CUSTOMER[SEGMENT]` | Dropdown |

---

## 3. Page 1: Executive Summary

### Top Row — 6 KPI Cards
Use the **Card (new)** or **Card** visual for each:
1. **Total Sales** → Measure: `_Measures[Total Sales]` (`$2.30M` / `$2,297,200.86`)
2. **Total Profit** → Measure: `_Measures[Total Profit]` (`$286.40K` / `$286,397.02`)
3. **Profit Margin %** → Measure: `_Measures[Profit Margin %]` (`12.47%`)
4. **Order Count** → Measure: `_Measures[Order Count]` (`5,009`)
5. **Average Order Value** → Measure: `_Measures[Average Order Value]` (`$458.61`)
6. **MoM Sales Growth %** → Measure: `_Measures[MoM Sales Growth %]` *(tip: filter/select a specific month or show latest month via Top N `YEAR_MONTH` = 1)*

### Main Visuals
| Visual Title | Chart Type | Axis / Legend / Location | Values / Measures | Notes |
|---|---|---|---|---|
| **Monthly Sales & Profit Trend** | Line and stacked column chart (or Dual-axis Line chart) | **X-axis:** `DIM_DATE[YEAR_MONTH]` | **Column Y-axis:** `_Measures[Total Sales]`<br>**Line Y-axis:** `_Measures[Total Profit]` | Sort X-axis ascending by `YEAR_MONTH`. |
| **Sales by Region** | Clustered bar chart | **Y-axis:** `DIM_GEOGRAPHY[REGION]` | **X-axis:** `_Measures[Total Sales]` | Add `_Measures[Profit Margin %]` to **Tooltips**. |
| **Top 10 Products by Sales** | Clustered bar chart | **Y-axis:** `DIM_PRODUCT[PRODUCT_NAME]` | **X-axis:** `_Measures[Total Sales]` | In **Filters** pane on `PRODUCT_NAME`, set **Filter type = Top N → Top 10** by `_Measures[Total Sales]`. |

---

## 4. Page 2: Product and Category

| Visual Title | Chart Type | Axis / Rows / Legend | Values / Measures | Notes |
|---|---|---|---|---|
| **Category → Sub-Category → Product Drill-Down** | Matrix (or Stacked bar chart) | **Rows:** `DIM_PRODUCT[CATEGORY]` → `DIM_PRODUCT[SUB_CATEGORY]` → `DIM_PRODUCT[PRODUCT_NAME]` | **Values:** `_Measures[Total Sales]`, `_Measures[Total Profit]`, `_Measures[Profit Margin %]`, `_Measures[Loss-Making Orders %]` | Click the **forked drill-down icon** to explore Category → Sub-Category → Product. |
| **Profit by Sub-Category** | Clustered bar chart | **Y-axis:** `DIM_PRODUCT[SUB_CATEGORY]` | **X-axis:** `_Measures[Total Profit]` | Apply **Conditional Formatting** on Bars: Teal (`#008080`) if `>= 0`, Coral Red (`#D64550`) if `< 0`. |
| **Discount vs. Profit Analysis** | Scatter chart | **Values (Details):** `FACT_SALES[ORDER_ID]` (or `DIM_PRODUCT[SUB_CATEGORY]`)<br>**Legend:** `DIM_PRODUCT[CATEGORY]` | **X-axis:** `FACT_SALES[DISCOUNT]` (Average)<br>**Y-axis:** `_Measures[Total Profit]`<br>**Size:** `_Measures[Total Sales]` | Clearly shows how high discounts push orders into negative profit. |

---

## 5. Page 3: Regional and Customer

| Visual Title | Chart Type | Axis / Location / Legend | Values / Measures | Notes |
|---|---|---|---|---|
| **Sales & Profit by State** | Filled map (or Shape map) | **Location:** `DIM_GEOGRAPHY[STATE]`<br>*(set Data category = State or Province)* | **Color saturation / Tooltips:** `_Measures[Total Sales]`, `_Measures[Total Profit]`, `_Measures[Profit Margin %]` | Ensure `DIM_GEOGRAPHY[COUNTRY]` is also in hierarchy/filter (`United States`). |
| **Region & State Breakdown** | Clustered column chart | **X-axis:** `DIM_GEOGRAPHY[REGION]` → `DIM_GEOGRAPHY[STATE]` | **Y-axis:** `_Measures[Total Sales]`, `_Measures[Total Profit]` | Enables drill-down from Region to State. |
| **Sales by Customer Segment** | Donut chart | **Legend:** `DIM_CUSTOMER[SEGMENT]` | **Values:** `_Measures[Total Sales]`<br>**Tooltips:** `_Measures[Order Count]`, `_Measures[Profit Margin %]` | Shows Consumer vs. Corporate vs. Home Office share. |
| **Top 10 Customers** | Table (or Clustered bar chart) | **Rows / Y-axis:** `DIM_CUSTOMER[CUSTOMER_NAME]`, `DIM_CUSTOMER[SEGMENT]` | **Values:** `_Measures[Total Sales]`, `_Measures[Total Profit]`, `_Measures[Order Count]` | Filter `CUSTOMER_NAME` to **Top 10** by `_Measures[Total Sales]`. |

---

## 6. Dashboard Verification Checklist (No Slicers Selected)
Before taking screenshots or publishing, clear all slicers and verify these exact numbers against our Phase 4 Oracle reconciliation:

- [ ] **Total Sales Card:** `$2,297,200.86`
- [ ] **Total Profit Card:** `$286,397.02`
- [ ] **Profit Margin % Card:** `12.47%`
- [ ] **Order Count Card:** `5,009`
- [ ] **Average Order Value Card:** `$458.61`
- [ ] **Date Range in Trend Chart:** `2014-01` to `2017-12` (48 months)
- [ ] **Regions Shown:** `Central`, `East`, `South`, `West` (4 regions)

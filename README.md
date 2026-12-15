# Sales Performance Dashboard (Python + Oracle SQL + Power BI)

An end-to-end data analytics and business intelligence pipeline built on the **Sample Superstore** retail dataset (`9,994` order line items, `2014–2017`). Raw CSV data is profiled and cleaned in **Python (pandas)**, modeled into a **Star Schema** in **Oracle AI Database 26ai Free**, reconciled automatically between Python and Oracle, exported to a flat analytics CSV (`data_export/sales_flat.csv`), and visualized in a 1-page **Power BI** dashboard.

---

## 1. Business Problem
Across `9,994` order lines (`5,009` unique orders) generating **$2,297,200.86 in sales** and **$286,397.02 in profit** (`12.47%` margin), **1,871 line items** (`18.7%`) are loss-making. Leadership needs a reliable, reconciled dashboard to track revenue, profit margins, regional performance, and discount-driven losses across time and product hierarchies.

## 2. Tech Stack & Architecture
- **Data Profiling & Cleaning:** Python `3.13`, `pandas 2.2.3`
- **Data Warehouse & SQL Analytics:** Oracle AI Database 26ai Free (`FREEPDB1`), `oracledb 26.2.0`, `python-dotenv 1.2.3`
- **BI & Visualization:** Power BI Desktop (DAX + Star Schema)

```text
Sample-Superstore.csv (Raw)
        │
        ▼  [python/profile_data.py & python/clean_data.py]
superstore_clean.csv (9,994 rows, 26 columns)
        │
        ▼  [sql/01_ddl.sql & python/load_to_oracle.py]
Oracle Star Schema (FACT_SALES + 4 DIM tables + 4 Views)
        │
        ├──► [python/reconcile.py] ──► reconciliation_report.md (0.0000% diff, PASS)
        │
        ▼  [python/export_from_oracle.py]
data_export/sales_flat.csv (9,994 rows, 27 columns)
        │
        ▼  [Power BI Desktop + DAX Measures]
Single-Page Sales Performance Dashboard (.pbix)
```

## 3. Folder Structure
```text
HCLproject/
├── data/                       # Raw dataset (not in repo — see Setup below)
│   └── Sample-Superstore.csv
├── data_clean/                 # Cleaned dataset
│   └── superstore_clean.csv
├── data_export/                # Flattened Oracle export for Power BI
│   └── sales_flat.csv
├── python/                     # Python ETL, export & reconciliation scripts
│   ├── profile_data.py
│   ├── clean_data.py
│   ├── load_to_oracle.py
│   ├── reconcile.py
│   └── export_from_oracle.py
├── sql/                        # Oracle DDL, analytical queries & Power BI views
│   ├── 01_ddl.sql
│   ├── 03_queries.sql
│   └── 04_views.sql
├── powerbi/                    # Power BI quick-build, DAX & layout guides
│   ├── quick_build.md
│   ├── oracle_connection.md
│   ├── dax_measures.md
│   └── dashboard_layout.md
├── docs/                       # Reports, ER diagram & presentation notes
│   ├── problem_statement.md
│   ├── kpi_definitions.md
│   ├── data_quality_report.md
│   ├── er_diagram.md
│   ├── oracle_xe_setup.md
│   ├── reconciliation_report.md
│   ├── insights_summary.md
│   ├── demo_script.md
│   └── viva_notes.md
├── .env.example                # Oracle credential template (copy to .env)
├── .gitignore                  # Excludes .env, data/, and cache files
├── requirements.txt            # Pinned Python dependencies
└── README.md
```

## 4. Setup & Run Steps

### Prerequisites
- Python 3.10+
- Oracle AI Database 26ai Free (or Oracle XE 18c/21c+) running on `localhost:1521/FREEPDB1`
- Power BI Desktop (64-bit)

### Steps
1. **Download the Raw Dataset (`data/` is excluded from Git):**
   Download `Sample-Superstore.csv` from Kaggle or directly from Hugging Face into `data/Sample-Superstore.csv`:
   ```powershell
   mkdir data -Force
   Invoke-WebRequest -Uri "https://huggingface.co/datasets/Vidulaae/sales-analysis/resolve/main/Sample%20-%20Superstore.csv" -OutFile "data\Sample-Superstore.csv"
   ```
2. **Install Python dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```
3. **Configure Oracle credentials:**
   Copy `.env.example` to `.env` and fill in `ORACLE_USER`, `ORACLE_PASSWORD`, and `ORACLE_DSN` (create the Oracle user using `docs/oracle_xe_setup.md`).
4. **Profile & Clean Data:**
   ```powershell
   python python/profile_data.py
   python python/clean_data.py
   ```
5. **Create Star Schema, Load Data & Create Views:**
   - Run `sql/01_ddl.sql` against `FREEPDB1` as `sales_user`.
   - Load cleaned data into Oracle:
     ```powershell
     python python/load_to_oracle.py
     ```
   - Run `sql/04_views.sql` to create the 4 Power BI views (`VW_KPI_SUMMARY`, `VW_MONTHLY_TREND`, `VW_REGIONAL_SALES`, `VW_TOP_PRODUCTS`).
6. **Run Reconciliation & Export Flat CSV for Power BI:**
   ```powershell
   python python/reconcile.py
   python python/export_from_oracle.py
   ```
7. **Build Power BI Dashboard:**
   Follow `powerbi/quick_build.md` to load `data_export/sales_flat.csv` into Power BI Desktop and build the 1-page dashboard (no live Oracle connection or relationships required).

## 5. Core KPIs
| KPI | Formula | Baseline Value |
|---|---|---|
| **Total Sales** | `SUM(SALES)` | **$2,297,200.86** |
| **Total Profit** | `SUM(PROFIT)` | **$286,397.02** |
| **Profit Margin %** | `SUM(PROFIT) / SUM(SALES) * 100` | **12.47%** |
| **Order Count** | `COUNT(DISTINCT ORDER_ID)` | **5,009** |
| **Average Order Value (AOV)** | `SUM(SALES) / COUNT(DISTINCT ORDER_ID)` | **$458.61** |
| **MoM Sales Growth %** | `(Sales_t - Sales_{t-1}) / Sales_{t-1} * 100` | **-29.23%** (latest month `2017-12`) |

## 6. Reconciliation Results (`python/reconcile.py`)
| Check | Pandas (Clean CSV) | Oracle (`FACT_SALES` / Views) | Max Diff % | Status |
|---|---|---|---|---|
| Row Count | 9,994 | 9,994 | 0.0000% | **PASS** |
| Total Sales ($) | $2,297,200.86 | $2,297,200.86 | 0.0000% | **PASS** |
| Total Profit ($) | $286,397.02 | $286,397.02 | 0.0000% | **PASS** |
| Distinct Orders | 5,009 | 5,009 | 0.0000% | **PASS** |
| Top 10 Products | 10 products | 10 products | 0.0000% | **PASS** |
| Monthly Sales Trend | 48 months | 48 months | 0.0000% | **PASS** |

## 7. Key Business Insights
- **Discounts > 20% erode profit:** Orders with `0%` discount earn `+$320,987.60` (`29.51%` margin), whereas `> 20%` discounts lose `-$135,376.06` (`-37.32%` margin).
- **Loss-making sub-categories:** **Tables** (`-$17,725.48`), **Bookcases** (`-$3,472.56`), and **Supplies** (`-$1,189.10`) are net negative, pulling Furniture's overall margin down to `2.49%`.
- **Regional performance:** **West** leads (`$725,457.82` sales, `14.94%` margin); **Central** has the weakest margin (`7.92%`).
- **Seasonality:** **November** (`$352,461.07`) and **December** (`$325,293.50`) peak strongly, while **February** (`$59,751.25`) is the slowest month.
- *(See [docs/insights_summary.md](docs/insights_summary.md) for all 7 insights and recommendations.)*

## 8. Dashboard Preview
![Sales Performance Dashboard Preview](docs/screenshots/dashboard_preview.png)

*Dashboard preview generated from the project data (layout follows `powerbi/quick_build.md`). The Power BI `.pbix` was not built.*

## 9. Limitations & Future Work
- **Static historical snapshot:** Covers `2014–2017` US retail orders; no real-time streaming or automated daily refresh.
- **No cost-of-goods-sold (COGS) or returns table:** Margin is derived from provided `Profit` and `Sales` columns without separate return/refund tracking.
- **Future work:** Add a continuous calendar table with holiday flags, integrate a `FACT_RETURNS` table, and schedule automated ETL + Power BI Service refresh.

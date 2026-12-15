# KPI Definitions

All baseline values below are computed directly from the raw dataset (`data/Sample-Superstore.csv`, 9,994 rows, 2014-01-03 to 2017-12-30) via `python/profile_data.py`.

| # | KPI Name | Business Definition | Formula | Unit | Raw Baseline |
|---|----------|---------------------|---------|------|--------------|
| 1 | **Total Sales** | Total gross revenue across all order line items. | $\sum \text{Sales}$ | USD ($) | **$2,297,200.86** |
| 2 | **Total Profit** | Total net profit earned after discounts and costs. | $\sum \text{Profit}$ | USD ($) | **$286,397.02** |
| 3 | **Profit Margin %** | Percentage of sales revenue retained as profit. | $\frac{\sum \text{Profit}}{\sum \text{Sales}} \times 100$ | % | **12.47%** |
| 4 | **Order Count** | Number of unique customer orders placed (an order can have multiple line items). | $\text{COUNT(DISTINCT Order ID)}$ | Count | **5,009** |
| 5 | **Average Order Value (AOV)** | Average revenue generated per unique order. | $\frac{\sum \text{Sales}}{\text{COUNT(DISTINCT Order ID)}}$ | USD ($) | **$458.61** |
| 6 | **Month-over-Month (MoM) Sales Growth %** | Percentage change in monthly sales compared to the immediately preceding month. | $\frac{\text{Sales}_t - \text{Sales}_{t-1}}{\text{Sales}_{t-1}} \times 100$ | % | **-29.23%** (latest month: 2017-12, $83,829.32; avg across 47 transitions: **41.56%**) |

## Notes for Implementation
- **Order Count vs. Row Count:** Do not use `COUNT(*)` for Order Count. `Sample-Superstore.csv` has **9,994** line-item rows but **5,009** distinct `Order ID`s.
- **Profit Margin %:** Always compute as `SUM(Profit) / SUM(Sales)` (weighted ratio), never `AVERAGE(Profit / Sales)` across rows.
- **MoM Sales Growth %:** Requires ordering by calendar month (`YYYY-MM`). The first month (`2014-01`) has no prior month, so its MoM growth is `NULL` / blank.

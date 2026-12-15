# Power BI DAX Measures (`powerbi/dax_measures.md`)

## Where to Put These Measures
**Recommended best practice:** Create a dedicated **`_Measures`** table so all KPIs stay organized in one place:
1. In Power BI Desktop, go to **Home** → **Enter data** → name the table `_Measures` → click **Load**.
2. Right-click `_Measures` → **New measure**, paste each formula below, and set its **Format** (Currency, Percentage, or Whole Number).
3. Once you add your first measure, you can hide the blank `Column1` in `_Measures` so Power BI displays it with a calculator icon at the top of the Data pane.

*(Alternatively, you can create all of these measures directly inside `FACT_SALES`.)*

---

## 1. Core KPI Measures (Place in `_Measures`)

### 1. Total Sales
*Format: Currency (`$#,##0.00`)*
```dax
Total Sales = SUM(FACT_SALES[SALES])
```

### 2. Total Profit
*Format: Currency (`$#,##0.00`)*
```dax
Total Profit = SUM(FACT_SALES[PROFIT])
```

### 3. Profit Margin %
*Format: Percentage (`0.00%`)*
```dax
Profit Margin % =
DIVIDE([Total Profit], [Total Sales], 0)
```

### 4. Order Count
*Format: Whole Number (`#,##0`)*
```dax
Order Count = DISTINCTCOUNT(FACT_SALES[ORDER_ID])
```

### 5. Average Order Value
*Format: Currency (`$#,##0.00`)*
```dax
Average Order Value =
DIVIDE([Total Sales], [Order Count], 0)
```

---

## 2. Time-Intelligence & Growth Measures (Place in `_Measures`)
*(Requires `DIM_DATE` marked as a Date Table using `DIM_DATE[FULL_DATE]`.)*

### 6. Sales Last Month
*Format: Currency (`$#,##0.00`)*
```dax
Sales Last Month =
CALCULATE(
    [Total Sales],
    DATEADD(DIM_DATE[FULL_DATE], -1, MONTH)
)
```

### 7. MoM Sales Growth %
*Format: Percentage (`0.00%`)*
```dax
MoM Sales Growth % =
VAR PrevMonthSales = [Sales Last Month]
RETURN
    IF(
        ISBLANK(PrevMonthSales),
        BLANK(),
        DIVIDE([Total Sales] - PrevMonthSales, PrevMonthSales, 0)
    )
```

### 8. Sales YoY %
*Format: Percentage (`0.00%`)*
```dax
Sales YoY % =
VAR PrevYearSales =
    CALCULATE(
        [Total Sales],
        SAMEPERIODLASTYEAR(DIM_DATE[FULL_DATE])
    )
RETURN
    IF(
        ISBLANK(PrevYearSales),
        BLANK(),
        DIVIDE([Total Sales] - PrevYearSales, PrevYearSales, 0)
    )
```

---

## 3. Profitability Risk Measure (Place in `_Measures`)

### 9. Loss-Making Orders %
*Format: Percentage (`0.00%`)*
```dax
Loss-Making Orders % =
VAR LossOrders =
    COUNTROWS(
        FILTER(
            VALUES(FACT_SALES[ORDER_ID]),
            [Total Profit] < 0
        )
    )
RETURN
    DIVIDE(LossOrders, [Order Count], 0)
```

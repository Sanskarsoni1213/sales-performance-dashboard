# Reconciliation Report: Pandas vs. Oracle

**Tolerance threshold:** `0.1%` maximum allowed difference.

## 1. Summary PASS/FAIL Table

| Check | Pandas (Clean CSV) | Oracle (`FACT_SALES` / Views) | Max Diff % | Status |
|-------|--------------------|-------------------------------|------------|--------|
| Row Count | 9,994 | 9,994 | 0.0000% | **PASS** |
| Total Sales ($) | $2,297,200.86 | $2,297,200.86 | 0.0000% | **PASS** |
| Total Profit ($) | $286,397.02 | $286,397.02 | 0.0000% | **PASS** |
| Distinct Orders | 5,009 | 5,009 | 0.0000% | **PASS** |
| Top 10 Products | 10 products | 10 products | 0.0000% | **PASS** |
| Monthly Sales Trend | 48 months | 48 months | 0.0000% | **PASS** |

## 2. Top 10 Products Comparison

| Rank | Product ID | Product Name | Pandas Sales | Oracle Sales | Diff % |
|------|------------|--------------|--------------|--------------|--------|
| 8 | TEC-CO-10004722 | Canon imageCLASS 2200 Advanced Copier | $61,599.82 | $61,599.82 | 0.0000% |
| 4 | OFF-BI-10003527 | Fellowes PB500 Electric Punch Plastic Comb Binding Machine with Manual Bind | $27,453.38 | $27,453.38 | 0.0000% |
| 10 | TEC-MA-10002412 | Cisco TelePresence System EX90 Videoconferencing Unit | $22,638.48 | $22,638.48 | 0.0000% |
| 1 | FUR-CH-10002024 | HON 5400 Series Task Chairs for Big and Tall | $21,870.58 | $21,870.58 | 0.0000% |
| 3 | OFF-BI-10001359 | GBC DocuBind TL300 Electric Binding System | $19,823.48 | $19,823.48 | 0.0000% |
| 2 | OFF-BI-10000545 | GBC Ibimaster 500 Manual ProClick Binding System | $19,024.50 | $19,024.50 | 0.0000% |
| 7 | TEC-CO-10001449 | Hewlett Packard LaserJet 3310 Copier | $18,839.69 | $18,839.69 | 0.0000% |
| 9 | TEC-MA-10001127 | HP Designjet T520 Inkjet Large Format Printer - 24" Color | $18,374.90 | $18,374.90 | 0.0000% |
| 5 | OFF-BI-10004995 | GBC DocuBind P400 Electric Binding System | $17,965.07 | $17,965.07 | 0.0000% |
| 6 | OFF-SU-10000151 | High Speed Automatic Electric Letter Opener | $17,030.31 | $17,030.31 | 0.0000% |

## 3. Monthly Sales Trend Comparison

- **Months compared:** 48 (from `2014-01` to `2017-12`)
- **Max monthly difference:** `0.0000%`
- **Status:** **PASS**

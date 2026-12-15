# Problem Statement: Sales Performance Dashboard

## 1. Business Context
A national retail company operating across the United States (**4 regions**, **49 states**, **531 cities**) sells products across **3 categories** (*Furniture*, *Office Supplies*, *Technology*) and **17 sub-categories** to **793 customers** (*Consumer*, *Corporate*, *Home Office*).

Between **2014-01-03 and 2017-12-30** (48 months), the company recorded **9,994 order line items** across **5,009 unique orders**, generating **$2,297,200.86 in total sales** and **$286,397.02 in total profit** (an overall profit margin of **12.47%**). However, **1,871 line items** (about 18.7% of all rows) resulted in negative profit (losses up to **-$6,599.98**), showing that high sales volume does not always translate into profitability.

## 2. Problem to Solve
Leadership lacks a unified, interactive view of sales and profit performance across time, regions, and product hierarchies. Without clean, structured reporting:
- Loss-making products, sub-categories, or discount patterns are hidden inside raw transaction spreadsheets.
- Regional and monthly performance trends cannot be tracked consistently across teams.
- Raw CSV data has type and formatting quirks (such as `windows-1252` encoding, string dates, `Postal Code` stored as integers that drop leading zeros, and duplicate `(Order ID, Product ID)` line items) that must be cleaned before loading into a relational warehouse.

## 3. Project Objective
Build an end-to-end, industry-grade **Sales Performance Dashboard** pipeline:
1. **Clean & Validate (Python / pandas):** Standardize dates, text, and numeric fields, log every data quality rule, and export a clean dataset.
2. **Model & Store (Oracle SQL):** Load the cleaned data into an Oracle XE **Star Schema** (`FACT_SALES` + 4 dimension tables) and build analytical queries and Power BI views.
3. **Reconcile (Python + Oracle):** Verify that row counts, total sales, top products, and monthly trends match between Python and Oracle within 0.1%.
4. **Visualize (Power BI):** Present executive KPIs, monthly trends, regional performance, top 10 products, and Category → Sub-Category → Product drill-downs.

## 4. Target Audience & Key Questions
- **Sales & Regional Managers:** Which regions and states drive the most revenue and profit? Where are margins weakest?
- **Category & Product Managers:** Which top 10 products generate the most sales, and which sub-categories or products are losing money?
- **Executive Leadership:** How are total sales, profit margin, and month-over-month (MoM) growth trending across the 4-year period?

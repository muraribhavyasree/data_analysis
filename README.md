# Retail Sales Data Analysis | Python, Pandas, SQL, Excel

Run order (Python 3.9+, pandas, openpyxl):
1. `python generate_data.py`   -> raw_sales.csv (synthetic, messy: duplicates, nulls, mixed dates, inconsistent text)
2. `python retail_analysis.py` -> cleans data, runs EDA, loads SQLite, runs queries.sql, writes cleaned_sales.csv
3. `python build_dashboard.py` -> retail_dashboard.xlsx (Data, Analysis, Dashboard sheets)

Swap in a real dataset (e.g. Kaggle "Superstore") by replacing raw_sales.csv and adjusting column names.

Cleaning summary: 150 duplicates removed; text standardized (case, whitespace, Bangalore -> Bengaluru);
3 date formats unified; 15 invalid quantities fixed; nulls filled (median per product for quantity/price, "Unknown" for city/payment).

Key findings: Rs 47.2M revenue, 14.0% margin. Electronics = 60% of revenue but ~23% of profit; Tablets have ~1% margin;
20% discounts cut margin to ~1% with no increase in units per order; Mumbai is the top city; December is the peak month.

To add real PivotTables in Excel: Data sheet > Insert > PivotTable (+ Slicers for City and Category).

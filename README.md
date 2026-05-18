# Retail Sales Intelligence Dashboard

End-to-end retail analytics pipeline: Python data prep → Advanced SQL (MySQL) → Power BI dashboard → Tableau story.

## Tech Stack
- **Python** — data generation, EDA, RFM analysis (pandas, matplotlib, seaborn)
- **MySQL** — data warehouse + 7 advanced SQL views (window functions, CTEs)
- **Power BI** — executive KPI dashboard with DAX measures
- **Tableau** — map view + sales forecasting story
- **Excel** — pricing sensitivity What-If model

## Project Structure
```
retail-sales-dashboard/
├── data_prep.py         # Data generation, EDA, RFM analysis
├── sql_queries.sql      # 7 advanced SQL views for Power BI/Tableau
├── requirements.txt
└── README.md
```

## Quick Start

### Step 1 — Generate & analyze data
```bash
pip install -r requirements.txt
python data_prep.py
```
Outputs: `retail_clean.csv`, `rfm_analysis.csv`, `retail_eda.png`

### Step 2 — Load into MySQL
```bash
mysql -u root -p < sql_queries.sql
```
Or uncomment `save_to_mysql()` in `data_prep.py` and run again.

### Step 3 — Power BI Dashboard
1. Open Power BI Desktop
2. Get Data → MySQL → connect to `retail_db`
3. Import views: `vw_quarterly_kpi`, `vw_region_rank`, `vw_top_products`, `vw_rfm_summary`
4. Create DAX measures (see `sql_queries.sql` bottom section)
5. Build 3 pages:
   - **Executive Summary**: Revenue, Profit, Margin KPI cards + trend line
   - **Regional Performance**: Map + bar chart + rank table
   - **Product Analysis**: Top/bottom products + discount impact

### Step 4 — Tableau Dashboard
1. Connect to `retail_clean.csv`
2. Build India state map: State → Color by Total Sales
3. Add Year/Quarter/Category filters
4. Enable Forecast on the trend chart
5. Create a Story: "FY2023 Sales Review & FY2024 Forecast"

## SQL Views Summary
| View | Purpose |
|------|---------|
| `vw_yoy_growth` | Year-over-Year sales & growth % |
| `vw_rolling_avg` | 3-month rolling average |
| `vw_region_rank` | Region ranking by sales & profit |
| `vw_top_products` | Top 10 sub-categories by profit |
| `vw_rfm_summary` | Customer segmentation (Champion, Loyal, At Risk, Lost) |
| `vw_discount_impact` | How discount bands affect profit margin |
| `vw_quarterly_kpi` | Full quarterly KPI metrics |

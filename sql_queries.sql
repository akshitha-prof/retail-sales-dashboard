-- ============================================================
--  Retail Sales Intelligence — Advanced SQL Queries
--  Connect these to Power BI / Tableau as Views
-- ============================================================

USE retail_db;

-- ── 1. Year-over-Year Sales Growth ───────────────────────────────────────────
CREATE OR REPLACE VIEW vw_yoy_growth AS
SELECT
    Year,
    ROUND(SUM(Sales), 2)                                              AS Total_Sales,
    ROUND(SUM(Profit), 2)                                             AS Total_Profit,
    ROUND(AVG(Profit_Margin), 2)                                      AS Avg_Margin_Pct,
    LAG(SUM(Sales)) OVER (ORDER BY Year)                              AS Prev_Year_Sales,
    ROUND(
        (SUM(Sales) - LAG(SUM(Sales)) OVER (ORDER BY Year))
        / LAG(SUM(Sales)) OVER (ORDER BY Year) * 100, 2
    )                                                                  AS YoY_Growth_Pct
FROM sales
GROUP BY Year
ORDER BY Year;

-- ── 2. Rolling 3-Month Average Sales ─────────────────────────────────────────
CREATE OR REPLACE VIEW vw_rolling_avg AS
SELECT
    Year, Month,
    ROUND(SUM(Sales), 2) AS Monthly_Sales,
    ROUND(AVG(SUM(Sales)) OVER (
        ORDER BY Year, Month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2) AS Rolling_3M_Avg
FROM sales
GROUP BY Year, Month
ORDER BY Year, Month;

-- ── 3. Regional Performance Ranking ──────────────────────────────────────────
CREATE OR REPLACE VIEW vw_region_rank AS
SELECT
    Region,
    ROUND(SUM(Sales), 2)   AS Total_Sales,
    ROUND(SUM(Profit), 2)  AS Total_Profit,
    COUNT(DISTINCT Customer_ID) AS Unique_Customers,
    RANK() OVER (ORDER BY SUM(Sales) DESC) AS Sales_Rank,
    RANK() OVER (ORDER BY SUM(Profit) DESC) AS Profit_Rank
FROM sales
GROUP BY Region;

-- ── 4. Top 10 Products by Profit ─────────────────────────────────────────────
CREATE OR REPLACE VIEW vw_top_products AS
SELECT
    Sub_Category,
    Category,
    ROUND(SUM(Sales), 2)          AS Total_Sales,
    ROUND(SUM(Profit), 2)         AS Total_Profit,
    ROUND(AVG(Profit_Margin), 2)  AS Avg_Margin,
    SUM(Quantity)                 AS Units_Sold,
    RANK() OVER (ORDER BY SUM(Profit) DESC) AS Profit_Rank
FROM sales
GROUP BY Sub_Category, Category
ORDER BY Profit_Rank
LIMIT 10;

-- ── 5. RFM Customer Segments (summary) ───────────────────────────────────────
CREATE OR REPLACE VIEW vw_rfm_summary AS
WITH rfm AS (
    SELECT
        Customer_ID,
        DATEDIFF(CURDATE(), MAX(Order_Date))    AS Recency_Days,
        COUNT(DISTINCT Order_ID)                 AS Frequency,
        ROUND(SUM(Sales), 2)                    AS Monetary
    FROM sales
    GROUP BY Customer_ID
)
SELECT
    Customer_ID,
    Recency_Days,
    Frequency,
    Monetary,
    CASE
        WHEN Recency_Days <= 90  AND Frequency >= 5 AND Monetary >= 5000 THEN 'Champion'
        WHEN Recency_Days <= 180 AND Frequency >= 3                       THEN 'Loyal'
        WHEN Recency_Days <= 90                                            THEN 'Recent'
        WHEN Recency_Days > 365                                            THEN 'Lost'
        ELSE 'At Risk'
    END AS Customer_Segment
FROM rfm
ORDER BY Monetary DESC;

-- ── 6. Discount Impact on Profit ─────────────────────────────────────────────
CREATE OR REPLACE VIEW vw_discount_impact AS
SELECT
    CASE
        WHEN Discount = 0          THEN '0% (No Discount)'
        WHEN Discount <= 0.10      THEN '1–10%'
        WHEN Discount <= 0.20      THEN '11–20%'
        WHEN Discount <= 0.30      THEN '21–30%'
        ELSE '31%+'
    END AS Discount_Band,
    COUNT(*)                      AS Order_Count,
    ROUND(AVG(Profit_Margin), 2)  AS Avg_Profit_Margin,
    ROUND(SUM(Sales), 2)          AS Total_Sales,
    ROUND(SUM(Profit), 2)         AS Total_Profit
FROM sales
GROUP BY Discount_Band
ORDER BY Avg_Profit_Margin DESC;

-- ── 7. Quarterly KPI Dashboard View ──────────────────────────────────────────
CREATE OR REPLACE VIEW vw_quarterly_kpi AS
SELECT
    Year,
    Quarter,
    CONCAT('Q', Quarter, ' ', Year)      AS Period_Label,
    ROUND(SUM(Sales), 2)                 AS Revenue,
    ROUND(SUM(Profit), 2)                AS Profit,
    ROUND(AVG(Profit_Margin), 2)         AS Margin_Pct,
    COUNT(DISTINCT Order_ID)             AS Orders,
    COUNT(DISTINCT Customer_ID)          AS Customers,
    ROUND(SUM(Sales) / COUNT(DISTINCT Order_ID), 2) AS Avg_Order_Value
FROM sales
GROUP BY Year, Quarter
ORDER BY Year, Quarter;

-- ── Power BI DAX Measures (reference) ────────────────────────────────────────
/*
TOTAL REVENUE    = SUM(sales[Sales])
TOTAL PROFIT     = SUM(sales[Profit])
PROFIT MARGIN %  = DIVIDE([TOTAL PROFIT], [TOTAL REVENUE]) * 100
MOM GROWTH %     = DIVIDE([TOTAL REVENUE] - CALCULATE([TOTAL REVENUE], PREVIOUSMONTH('sales'[Order_Date])),
                          CALCULATE([TOTAL REVENUE], PREVIOUSMONTH('sales'[Order_Date]))) * 100
CUSTOMER LTV     = DIVIDE([TOTAL REVENUE], DISTINCTCOUNT(sales[Customer_ID]))
*/

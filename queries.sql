-- Retail Sales Analysis: SQL queries (SQLite syntax; table: sales)
-- Columns: order_id, order_date, month, customer_id, city, category, product,
--          quantity, unit_price, unit_cost, discount, payment_method, sales, profit

-- Q1. Overall KPIs
SELECT COUNT(*) AS orders, ROUND(SUM(sales), 0) AS revenue, ROUND(SUM(profit), 0) AS profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 1) AS profit_margin_pct,
       ROUND(AVG(sales), 0) AS avg_order_value
FROM sales;

-- Q2. Revenue and profit by category (GROUP BY + ORDER BY)
SELECT category, ROUND(SUM(sales), 0) AS revenue, ROUND(SUM(profit), 0) AS profit,
       ROUND(100.0 * SUM(sales) / (SELECT SUM(sales) FROM sales), 1) AS revenue_share_pct
FROM sales GROUP BY category ORDER BY revenue DESC;

-- Q3. Top 5 products by revenue
SELECT product, category, SUM(quantity) AS units_sold, ROUND(SUM(sales), 0) AS revenue
FROM sales GROUP BY product, category ORDER BY revenue DESC LIMIT 5;

-- Q4. Cities ranked by revenue (filter: only cities with 100+ orders)
SELECT city, COUNT(*) AS orders, ROUND(SUM(sales), 0) AS revenue, ROUND(SUM(profit), 0) AS profit
FROM sales GROUP BY city HAVING COUNT(*) >= 100 ORDER BY revenue DESC;

-- Q5. Monthly revenue with month-over-month growth (window function)
WITH m AS (SELECT month, SUM(sales) AS revenue FROM sales GROUP BY month)
SELECT month, ROUND(revenue, 0) AS revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month)) / LAG(revenue) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM m ORDER BY month;

-- Q6. Does discounting help? Average basket size and margin by discount level
SELECT discount, COUNT(*) AS orders, ROUND(AVG(quantity), 2) AS avg_qty,
       ROUND(100.0 * SUM(profit) / SUM(sales), 1) AS margin_pct
FROM sales GROUP BY discount ORDER BY discount;

-- Q7. Best-selling category in each city (CTE + RANK)
WITH r AS (SELECT city, category, SUM(sales) AS revenue,
                  RANK() OVER (PARTITION BY city ORDER BY SUM(sales) DESC) AS rnk
           FROM sales GROUP BY city, category)
SELECT city, category, ROUND(revenue, 0) AS revenue FROM r WHERE rnk = 1 ORDER BY revenue DESC;

-- Q8. Repeat customers: top 5 by lifetime spend
SELECT customer_id, COUNT(*) AS orders, ROUND(SUM(sales), 0) AS total_spent
FROM sales GROUP BY customer_id HAVING COUNT(*) > 1 ORDER BY total_spent DESC LIMIT 5;

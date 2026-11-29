-- 1. Total revenue, profit and units
SELECT SUM(total) AS total_revenue, SUM(gross_income) AS gross_profit,
       SUM(quantity) AS units_sold FROM sales;

-- 2. Revenue and profit by branch
SELECT branch, SUM(total) AS revenue, SUM(gross_income) AS profit
FROM sales GROUP BY branch ORDER BY revenue DESC;

-- 3. Best-performing product categories
SELECT product_line, SUM(total) AS revenue, SUM(quantity) AS units
FROM sales GROUP BY product_line ORDER BY revenue DESC;

-- 4. Payment method preferences
SELECT payment, COUNT(*) AS transactions, SUM(total) AS revenue
FROM sales GROUP BY payment ORDER BY transactions DESC;

-- 5. Customer type comparison
SELECT customer_type, COUNT(DISTINCT invoice_id) AS transactions,
       SUM(total) AS revenue, AVG(rating) AS avg_rating
FROM sales GROUP BY customer_type;

-- 6. Daily sales trend
SELECT DATE(date) AS sales_date, SUM(total) AS revenue
FROM sales GROUP BY DATE(date) ORDER BY sales_date;

-- 7. Time-of-day performance
SELECT CASE WHEN HOUR(time) < 12 THEN 'Morning'
            WHEN HOUR(time) < 17 THEN 'Afternoon' ELSE 'Evening' END AS time_period,
       SUM(total) AS revenue
FROM sales GROUP BY time_period ORDER BY revenue DESC;

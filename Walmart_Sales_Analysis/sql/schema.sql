CREATE DATABASE IF NOT EXISTS walmart_sales;
USE walmart_sales;
-- The Python ETL writes the cleaned dataframe to a table named sales.
-- This view gives a reusable monthly summary.
CREATE OR REPLACE VIEW monthly_sales_summary AS
SELECT YEAR(date) AS sales_year, MONTH(date) AS sales_month,
       SUM(total) AS revenue, SUM(gross_income) AS gross_profit,
       SUM(quantity) AS units_sold
FROM sales
GROUP BY YEAR(date), MONTH(date);

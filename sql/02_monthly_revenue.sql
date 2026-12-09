-- 02_monthly_revenue.sql
-- Q1: How does revenue move month by month, and is the business growing?
SELECT
    DATE_TRUNC('month', invoice_date)::DATE      AS month,
    COUNT(DISTINCT invoice)                      AS orders,
    COUNT(DISTINCT customer_id)                  AS buying_customers,
    ROUND(SUM(line_revenue), 2)                  AS revenue,
    ROUND(SUM(line_revenue) / COUNT(DISTINCT invoice), 2) AS avg_order_value
FROM sales
GROUP BY 1
ORDER BY 1;

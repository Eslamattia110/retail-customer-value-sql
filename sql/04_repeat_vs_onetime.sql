-- 04_repeat_vs_onetime.sql
-- Q3: Do customers come back? Revenue split between one-time and repeat buyers.
WITH orders_per_customer AS (
    SELECT
        customer_id,
        COUNT(DISTINCT invoice) AS orders,
        SUM(line_revenue)       AS revenue
    FROM sales
    WHERE customer_id IS NOT NULL
    GROUP BY 1
)
SELECT
    CASE WHEN orders = 1 THEN '1 order' ELSE '2+ orders' END AS buyer_type,
    COUNT(*)                                                  AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)         AS pct_of_customers,
    ROUND(SUM(revenue), 2)                                    AS revenue,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS pct_of_revenue,
    ROUND(AVG(revenue), 2)                                    AS avg_lifetime_revenue
FROM orders_per_customer
GROUP BY 1
ORDER BY 1;

-- 03_customer_concentration.sql
-- Q2: How concentrated is revenue across customers?
WITH customer_revenue AS (
    SELECT
        customer_id,
        SUM(line_revenue) AS revenue
    FROM sales
    WHERE customer_id IS NOT NULL
    GROUP BY 1
),
ranked AS (
    SELECT
        customer_id,
        revenue,
        NTILE(100) OVER (ORDER BY revenue DESC) AS pct_group
    FROM customer_revenue
)
SELECT
    pct_group,
    COUNT(*)                AS customers,
    ROUND(SUM(revenue), 2)  AS revenue,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS pct_of_revenue,
    ROUND(100.0 * SUM(SUM(revenue)) OVER (ORDER BY pct_group)
          / SUM(SUM(revenue)) OVER (), 2) AS cumulative_pct_of_revenue
FROM ranked
GROUP BY pct_group
ORDER BY pct_group;

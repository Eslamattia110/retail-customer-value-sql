-- 06_revenue_at_risk.sql
-- Q5: Which high-value customers have gone quiet, and how much did they spend
-- in their last year of buying? High value = top 20% of customers by lifetime
-- revenue (same percentile boundary as 03_customer_concentration.sql).
-- Reference date = the last order date in the data.
WITH ref AS (
    SELECT MAX(invoice_date)::DATE AS as_of FROM sales
),
customer_stats AS (
    SELECT
        s.customer_id,
        MIN(s.invoice_date)::DATE                            AS first_order,
        MAX(s.invoice_date)::DATE                            AS last_order,
        COUNT(DISTINCT s.invoice)                            AS orders,
        SUM(s.line_revenue)                                  AS lifetime_revenue
    FROM sales s
    WHERE s.customer_id IS NOT NULL
    GROUP BY 1
),
last_year_spend AS (
    SELECT
        c.customer_id,
        SUM(s.line_revenue) AS spend_last_365_days
    FROM customer_stats c
    JOIN sales s
      ON s.customer_id = c.customer_id
     AND s.invoice_date::DATE >  c.last_order - INTERVAL 365 DAY
     AND s.invoice_date::DATE <= c.last_order
    GROUP BY 1
),
scored AS (
    SELECT
        c.*,
        l.spend_last_365_days,
        DATEDIFF('day', c.last_order, (SELECT as_of FROM ref)) AS days_since_last_order,
        NTILE(100) OVER (ORDER BY c.lifetime_revenue DESC)     AS revenue_percentile
    FROM customer_stats c
    JOIN last_year_spend l USING (customer_id)
)
SELECT
    CASE
        WHEN days_since_last_order <= 90  THEN 'active (0-90 days)'
        WHEN days_since_last_order <= 180 THEN 'slipping (91-180 days)'
        ELSE 'dormant (180+ days)'
    END                                                        AS status,
    COUNT(*)                                                   AS customers,
    ROUND(SUM(lifetime_revenue), 2)                            AS lifetime_revenue,
    ROUND(SUM(spend_last_365_days), 2)                         AS spend_in_last_year_of_buying
FROM scored
WHERE revenue_percentile <= 20
GROUP BY 1
ORDER BY 1;

-- 05_cohort_retention.sql
-- Q4: Of the customers acquired in a given month, how many are still buying
-- N months later? Cohort = month of first purchase.
WITH first_purchase AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(invoice_date))::DATE AS cohort_month
    FROM sales
    WHERE customer_id IS NOT NULL
    GROUP BY 1
),
activity AS (
    SELECT DISTINCT
        s.customer_id,
        DATE_TRUNC('month', s.invoice_date)::DATE AS activity_month
    FROM sales s
    WHERE s.customer_id IS NOT NULL
),
cohort_size AS (
    SELECT cohort_month, COUNT(*) AS customers
    FROM first_purchase
    GROUP BY 1
)
SELECT
    f.cohort_month,
    cs.customers                                            AS cohort_customers,
    DATEDIFF('month', f.cohort_month, a.activity_month)     AS month_number,
    COUNT(DISTINCT a.customer_id)                           AS active_customers,
    ROUND(100.0 * COUNT(DISTINCT a.customer_id) / cs.customers, 1) AS retention_pct
FROM first_purchase f
JOIN activity a       ON a.customer_id = f.customer_id
JOIN cohort_size cs   ON cs.cohort_month = f.cohort_month
WHERE DATEDIFF('month', f.cohort_month, a.activity_month) BETWEEN 0 AND 12
GROUP BY 1, 2, 3
ORDER BY 1, 3;

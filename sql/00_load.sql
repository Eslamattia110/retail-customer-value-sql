-- 00_load.sql
-- Loads the raw CSV produced by scripts/load_data.py into DuckDB.
-- Source: UCI Machine Learning Repository, "Online Retail II" (dataset id 502).
CREATE OR REPLACE TABLE raw AS
SELECT
    invoice::VARCHAR          AS invoice,
    stock_code::VARCHAR       AS stock_code,
    description::VARCHAR      AS description,
    quantity::INTEGER         AS quantity,
    invoice_date::TIMESTAMP   AS invoice_date,
    price::DOUBLE             AS price,
    customer_id::INTEGER      AS customer_id,
    country::VARCHAR          AS country
FROM read_csv_auto('data/online_retail_ii.csv', header = true);

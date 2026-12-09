-- 01_clean_view.sql
-- Cleaning rules, applied once and reused by every analysis query.
--
-- 1. Cancellations (invoice numbers starting with 'C') are removed from sales.
--    They are kept in their own view so the cancellation rate can be measured.
-- 2. Lines with quantity <= 0 are removed (stock write-offs, damaged goods).
-- 3. Lines with price <= 0 are removed (free items, manual price corrections).
-- 4. Non-merchandise lines are removed (postage, carriage, discounts, bank
--    charges, Amazon fees, manual adjustments, samples, gift vouchers, test
--    products). They are not product sales and would distort the analysis.
CREATE OR REPLACE VIEW sales AS
SELECT
    invoice,
    stock_code,
    description,
    quantity,
    invoice_date,
    price,
    customer_id,
    country,
    ROUND(quantity * price, 2) AS line_revenue
FROM raw
WHERE invoice NOT LIKE 'C%'
  AND quantity > 0
  AND price > 0
  AND stock_code NOT IN (
        'POST', 'DOT', 'M', 'C2', 'D', 'S', 'BANK CHARGES',
        'AMAZONFEE', 'ADJUST', 'PADS', 'CRUK', 'TEST001', 'TEST002'
      )
  AND stock_code NOT LIKE 'gift_%';

CREATE OR REPLACE VIEW cancellations AS
SELECT *
FROM raw
WHERE invoice LIKE 'C%';

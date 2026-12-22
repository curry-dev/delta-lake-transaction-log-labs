-- Databricks SQL notebook. Replace main.delta_labs with an authorized catalog.schema.
-- LAB ONLY: CREATE OR REPLACE removes previous sample state.
CREATE SCHEMA IF NOT EXISTS main.delta_labs;

CREATE OR REPLACE TABLE main.delta_labs.orders (
  order_id BIGINT, customer_id STRING, order_date DATE,
  amount DECIMAL(12,2), status STRING, updated_at TIMESTAMP
) USING DELTA;

INSERT INTO main.delta_labs.orders VALUES
(1001,'C01',DATE'2026-01-02',80.00,'PLACED',TIMESTAMP'2026-01-02 10:00:00'),
(1002,'C02',DATE'2026-01-02',125.50,'PLACED',TIMESTAMP'2026-01-02 10:05:00'),
(1003,'C01',DATE'2026-01-03',42.00,'PLACED',TIMESTAMP'2026-01-03 11:00:00'),
(1004,'C03',DATE'2026-01-03',190.00,'PLACED',TIMESTAMP'2026-01-03 11:30:00');

DESCRIBE DETAIL main.delta_labs.orders;
DESCRIBE HISTORY main.delta_labs.orders;
SELECT COUNT(*) AS row_count, SUM(amount) AS gross_amount FROM main.delta_labs.orders;
-- Expected from the reset lab: 4 rows, total 437.50.

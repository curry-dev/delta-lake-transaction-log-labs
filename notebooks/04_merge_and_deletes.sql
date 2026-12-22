-- Run 01 first. Changes are literal synthetic values to avoid external file paths.
-- The timestamp tie-breaker is important: source keys must be unique for MERGE.
CREATE OR REPLACE TEMP VIEW order_changes AS
SELECT * FROM VALUES
(1002, 'C02', DATE'2026-01-02', CAST(125.50 AS DECIMAL(12,2)), 'SHIPPED', TIMESTAMP'2026-01-04 12:00:00'),
(1003, 'C01', DATE'2026-01-03', CAST(42.00 AS DECIMAL(12,2)), 'CANCELLED', TIMESTAMP'2026-01-04 12:05:00'),
(1005, 'C04', DATE'2026-01-04', CAST(63.20 AS DECIMAL(12,2)), 'PLACED', TIMESTAMP'2026-01-04 12:10:00')
AS updates(order_id,customer_id,order_date,amount,status,updated_at);

MERGE INTO main.delta_labs.orders AS t
USING order_changes AS s
ON t.order_id = s.order_id
WHEN MATCHED AND s.updated_at > t.updated_at THEN UPDATE SET
 t.customer_id=s.customer_id,t.order_date=s.order_date,t.amount=s.amount,
 t.status=s.status,t.updated_at=s.updated_at
WHEN NOT MATCHED THEN INSERT (order_id,customer_id,order_date,amount,status,updated_at)
 VALUES (s.order_id,s.customer_id,s.order_date,s.amount,s.status,s.updated_at);

-- A repeated MERGE should not change current business values.
SELECT order_id,status,updated_at FROM main.delta_labs.orders ORDER BY order_id;

-- Deletion-vector opt-in: only enable on a throwaway table and compatible runtime.
CREATE OR REPLACE TABLE main.delta_labs.orders_dv_lab DEEP CLONE main.delta_labs.orders;
ALTER TABLE main.delta_labs.orders_dv_lab
 SET TBLPROPERTIES ('delta.enableDeletionVectors' = 'true');
DELETE FROM main.delta_labs.orders_dv_lab WHERE status = 'CANCELLED';
DESCRIBE DETAIL main.delta_labs.orders_dv_lab;
-- Enablement upgrades table features/protocol. Do not presume all clients can read it.

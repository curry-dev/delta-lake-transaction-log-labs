-- UniForm is an OPT-IN compatibility exercise. Requirements change by runtime.
-- Check current Delta/Databricks support and downstream-reader capabilities.
-- Keep this separate from primary orders because table protocol may be upgraded.
CREATE OR REPLACE TABLE main.delta_labs.uniform_lab (
  order_id BIGINT, amount DECIMAL(12,2)
) USING DELTA;
INSERT INTO main.delta_labs.uniform_lab VALUES (1,10.00),(2,20.00);

-- Illustrative command: execute only if the workspace/runtime supports UniForm
-- and you have confirmed interoperability requirements.
-- ALTER TABLE main.delta_labs.uniform_lab SET TBLPROPERTIES (
--   'delta.columnMapping.mode' = 'name',
--   'delta.enableIcebergCompatV2' = 'true',
--   'delta.universalFormat.enabledFormats' = 'iceberg'
-- );

DESCRIBE DETAIL main.delta_labs.uniform_lab;
DESCRIBE HISTORY main.delta_labs.uniform_lab;
-- Metadata generation and external reads are NOT validated by this repository.

-- Maintenance commands for a sandbox table; evaluate data volumes first.
DESCRIBE DETAIL main.delta_labs.orders;
-- Small sample tables will not demonstrate meaningful speed differences.
OPTIMIZE main.delta_labs.orders;
DESCRIBE HISTORY main.delta_labs.orders;

-- Traditional ZORDER and liquid clustering should not be combined on the same table.
-- ZORDER example (separate from liquid clustering):
-- OPTIMIZE main.delta_labs.orders ZORDER BY (customer_id);

-- Liquid clustering should be tested on a separate feature-compatible table.
-- CREATE TABLE main.delta_labs.orders_clustered
-- CLUSTER BY (customer_id) AS SELECT * FROM main.delta_labs.orders;
-- OPTIMIZE main.delta_labs.orders_clustered;

-- Verify query profile, pruning and files rewritten in a realistic environment.
-- Never infer a speedup just because OPTIMIZE completed successfully.

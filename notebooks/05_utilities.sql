-- Run 01 and 04 first. VERSION numbers depend on your actual commits.
DESCRIBE DETAIL main.delta_labs.orders;
DESCRIBE HISTORY main.delta_labs.orders;
SHOW TBLPROPERTIES main.delta_labs.orders;

-- Snapshot for comparison; independently stored clone takes more storage.
CREATE OR REPLACE TABLE main.delta_labs.orders_clone DEEP CLONE main.delta_labs.orders;
SELECT COUNT(*) FROM main.delta_labs.orders_clone;

-- Optional: only after inspecting actual history, change N to an existing version:
-- SELECT * FROM main.delta_labs.orders VERSION AS OF N;
-- RESTORE TABLE main.delta_labs.orders TO VERSION AS OF N;

-- VACUUM is intentionally not executed here. It deletes obsolete data files after
-- a retention interval and may make time travel impossible for older versions.
-- Review your organization's retention and streaming-reader requirements first.
-- VACUUM main.delta_labs.orders RETAIN 168 HOURS DRY RUN;

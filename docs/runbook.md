# Lab runbook

## Preflight

1. Confirm catalog and schema permissions, storage access and chosen Databricks Runtime.
2. Choose a disposable sandbox schema. All `CREATE OR REPLACE` commands are destructive to any table using the same name.
3. Set your actual catalog and schema in every notebook (examples use `main.delta_labs`).
4. For comparison, run `01` before other notebooks; `04` mutates the base orders data.
5. Run `python -m unittest discover -s tests -v` independently for local logic.

## Expected business-state checks

- **Initial data:** 4 orders; sum of amounts $437.50.
- **After one correction batch:** 5 current orders; `1002` SHIPPED; `1003` CANCELLED; `1005` newly inserted.
- **Active metric:** 4 orders excluding cancelled; active amount $458.70.
- **Replay:** same current-state rows after applying the identical correction batch again, although transaction history may differ if operations execute unnecessary writes.

## Failure and recovery notes

- Duplicate source keys in MERGE can create ambiguous matches. Deduplicate in the source staging query or DataFrame before MERGE.
- If CDF consumption fails after destination commit but before checkpoint update, reread the same version window and apply changes idempotently.
- `VACUUM` is excluded from the executable labs to protect reproducibility and time-travel history.
- RESTORE and protocol-changing properties are shown only as controlled examples, not automated cleanup.
- Feature settings may differ between serverless, classic compute and Databricks Runtime versions. Review docs and `DESCRIBE DETAIL` before enabling.

## What to capture if I execute this later

Record the runtime version, catalog, query profiles, `DESCRIBE HISTORY` outputs, CDF event types and compaction file statistics. Screenshots should be taken from the actual environment, not illustrated as completed run evidence.

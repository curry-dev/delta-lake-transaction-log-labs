# Delta Lake | Transactions, Change Data Feed & Optimization

![Architecture](assets/architecture.svg)

[![Databricks](https://img.shields.io/badge/Databricks-Delta_Lake-EF534F?style=flat-square)](https://delta.io/)
[![PySpark](https://img.shields.io/badge/PySpark-SQL-4479A1?style=flat-square)](https://spark.apache.org/)
[![Status](https://img.shields.io/badge/Status-Labs_prepared%2C_not_cloud--tested-9A7CAB?style=flat-square)](#implementation-status)

I use a small retail-order dataset to study what changes **inside a Delta table** when I append, update, delete, alter its schema, and consume its changes downstream. I organized this repository as a sequence of focused labs instead of a single large notebook. My goal is to connect Delta features to practical decisions in an incremental data pipeline.

> **Implementation status:** I prepared the Databricks SQL/PySpark scripts and verified the local Python examples. I have **not run these notebooks in a Databricks workspace** or validated cloud-specific behaviors on a configured catalog. The rows and outcomes in the docs are expected examples, not screenshots of executed jobs.

## What I covered

| Lab | Question I wanted to answer | Files |
| :--- | :--- | :--- |
| 01 · Table lifecycle | What makes a table a Delta table? | [`01_table_lifecycle.sql`](notebooks/01_table_lifecycle.sql) |
| 02 · Transaction log | Where do table versions and file actions come from? | [`02_transaction_log.py`](notebooks/02_transaction_log.py) |
| 03 · Schema changes | When should I reject versus evolve incoming columns? | [`03_schema_evolution.py`](notebooks/03_schema_evolution.py) |
| 04 · Upserts & deletion vectors | How do I apply changed orders idempotently? | [`04_merge_and_deletes.sql`](notebooks/04_merge_and_deletes.sql) |
| 05 · Table utilities | How do I inspect, clone, restore and clean up tables? | [`05_utilities.sql`](notebooks/05_utilities.sql) |
| 06 · Change Data Feed | How can downstream jobs process only changed rows? | [`06_change_data_feed.py`](notebooks/06_change_data_feed.py) |
| 07 · UniForm | How do I expose Delta tables through another reader format? | [`07_uniform.sql`](notebooks/07_uniform.sql) |
| 08 · Optimization | When do compaction, statistics or liquid clustering help? | [`08_optimization.sql`](notebooks/08_optimization.sql) |

## Architecture

I keep the write path simple: a baseline orders dataset, one correction batch, and an optional additional field. The main Delta table is the source of truth; a separate CDF consumer illustrates how a downstream aggregate could keep up with changes.

```mermaid
flowchart LR
    A[Initial orders CSV] --> B[Delta orders table]
    C[Corrections CSV] --> D[MERGE / DELETE]
    D --> B
    B --> E[Delta transaction log]
    E --> F[Change Data Feed]
    F --> G[Downstream order summary]
    B --> H[Optimize and inspect]
```

## My design choices

- **Business-key MERGE:** I use `order_id` as the matching key and a monotonically increasing `updated_at` as the tie-breaker for source duplicates. This keeps reruns deterministic for the sample batches. Production pipelines still need an explicit late-event policy and reconciliation.
- **Hard boundaries for schema evolution:** I do not turn on `autoMerge` globally. I explicitly allow a new `channel` column in the schema exercise and keep the core orders schema strict in the MERGE exercise.
- **CDF rather than full-table rereads:** I model checkpointing by table *version*, not by wall-clock time. Deletions and update pre/post-images need different handling, so I do not treat CDF as simple append-only data.
- **Explicit maintenance:** I show `OPTIMIZE` and `VACUUM` as controlled operational commands, not something to run after every batch. Retention requirements and concurrent readers need to be reviewed first.
- **Feature isolation:** UniForm, deletion vectors and liquid clustering have runtime, protocol and client-compatibility requirements. I keep these as opt-in labs rather than changing every example table.

## Repository layout

```text
delta-lake-transaction-log-labs/
├── notebooks/           # Eight runnable/illustrative Databricks labs
├── data/                # Small synthetic CSV batches
├── src/                 # Local deterministic change-plan model
├── tests/               # Unit tests (no Spark needed)
├── docs/                # Runbook, compatibility and expected results
├── assets/              # Architecture image
├── requirements-dev.txt
└── README.md
```

## Run locally

```bash
python -m venv .venv
# Activate the environment, then:
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python -m src.change_plan
```

The local implementation illustrates deduplication and idempotent upserts using standard Python. It **does not simulate ACID semantics, file transactions, the Delta log or CDF**; those require a Delta-capable Spark runtime.

## Run in Databricks

1. Use a sandbox workspace with permission to create a schema and tables. Choose a Databricks runtime supporting the features you intend to test.
2. Upload this repository as a Databricks Git folder or upload the SQL/Python files as notebooks.
3. Create a schema such as `main.delta_labs` or your permitted equivalent. Adjust the `catalog` / `schema` values in the SQL labs before execution.
4. Run `01` and `02` first to establish a table and inspect versions. Continue with the independent labs in numbered order as needed.
5. For `06`, turn on CDF **before** making the changes you want to capture. Start from a version at which CDF was enabled.
6. Run the opt-in `07` and `08` labs separately; consult the [compatibility notes](docs/compatibility.md) before enabling table features.

The SQL labs use `main.delta_labs` as a **placeholder**, not a pre-existing resource. The PySpark labs create a sandbox table under that namespace and are safe to rerun with the documented reset steps. This is lab code: do not run the cleanup statements against business tables.

## Key concepts I wanted to demonstrate

**The transaction log:** Each successful Delta commit changes the table version and records metadata and file actions. I inspect history and `_delta_log` without assuming a one-to-one mapping between log actions and business rows.

**Deletion vectors:** They can record row-level deletes without immediately rewriting all affected data files. Compatibility and storage maintenance matter; I compare the concept with a table that keeps the feature disabled.

**Schema evolution:** Changing the expected schema is a separate decision from accepting new data. I show an explicit `mergeSchema` example and keep incompatible type changes out of scope.

**Change Data Feed:** I consume insert, delete and update change types; update preimages are not inserted as new current rows. For a production aggregate I would persist the last successful table version and advance it only after the destination commit.

**UniForm:** UniForm generates compatibility metadata for interoperable table readers. It does not mean every external engine supports all Delta table features or that enabling it automatically migrates the dataset to another engine.

## Implementation status

| Area | Status |
| :--- | :--- |
| Original SQL and PySpark lab scripts | Prepared; **Databricks execution unverified** |
| Synthetic sample CSV batches | Included |
| Local change-plan model and tests | Verified locally |
| CDF consumer | Example only; **no streaming checkpoint tested** |
| Deletion vectors, UniForm, liquid clustering | Opt-in examples; runtime support unverified |
| Azure account, Unity Catalog storage and jobs | Not provisioned |

## Learning reference

I used [Ansh Lamba's *Delta Lake — The Ultimate Guide (With 2025 Updates)*](https://youtu.be/HQvAl0Bwpu8) as a topical learning reference. The code, sample scenario and explanations here were written for this repository, not copied from a course codebase. The referenced video is independently produced and is credited here; this repository is not affiliated with its creator.

I intentionally avoid making claims about completed cloud runs or observed performance gains. A natural next step is to execute the labs on a compatible Databricks runtime, capture real `DESCRIBE HISTORY` output and compare execution plans with representative data volumes.

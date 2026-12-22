# Compatibility and maintenance guardrails

This repository deliberately separates table-feature experiments from the baseline Delta table.

| Feature | Why I isolate it | Validation required before enablement |
| :--- | :--- | :--- |
| Deletion vectors | May raise table reader/writer protocol requirements. | Client runtime, maintenance rewrite behavior, downstream compatibility. |
| Column mapping | Renaming/dropping logical columns changes metadata semantics. | Protocol and streaming-reader restrictions. |
| Change Data Feed | Only available for compatible operations and requested versions. | Enablement version, retention, consumer reprocessing, downstream state. |
| UniForm | Generates interoperable metadata for compatible readers. | Supported runtime, Iceberg compatibility and external catalog/engine behavior. |
| Liquid clustering | Physical organization strategy can replace partition/ZORDER design. | Runtime/feature support, clustering keys, query patterns and maintenance. |
| VACUUM | Deletes obsolete files and can constrain history/time travel. | Minimum retention and slowest consumer's required read window. |

The commented feature options in `07_uniform.sql` are an **illustrative starting point**, not a compatibility guarantee. This repo does not contain Iceberg readers, credentials or external metastore setup. Consult the documentation for the exact versions in the target workspace.

Further reading: [Delta Lake documentation](https://docs.delta.io/), [Databricks Delta documentation](https://docs.databricks.com/en/delta/), [Learning reference video](https://youtu.be/HQvAl0Bwpu8).

# Databricks notebook source
# MAGIC %md
# MAGIC ## Transaction log exploration
# MAGIC I inspect metadata and commit actions. Log files describe state transitions,
# MAGIC not a simple CSV of business row changes.
# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import Row

TABLE = "main.delta_labs.orders"  # change for your catalog
history = spark.sql(f"DESCRIBE HISTORY {TABLE}")
display(history.select("version", "timestamp", "operation", "operationMetrics"))

# COMMAND ----------
detail = spark.sql(f"DESCRIBE DETAIL {TABLE}").first().asDict()
location = detail["location"]
print("Table location:", location)
# Only inspect the directory in a sandbox where the caller has storage access.
log_files = [f.path for f in dbutils.fs.ls(location.rstrip('/') + '/_delta_log/') if f.path.endswith('.json')]
print("Commit JSON log files:", len(log_files))
if log_files:
    # Delta checkpointing means listing JSON commits alone is not full table state.
    log_actions = spark.read.json(log_files)
    display(log_actions.select("add", "remove", "metaData", "protocol", "commitInfo").limit(20))

# Databricks notebook source
# MAGIC %md
# MAGIC ## Change Data Feed
# MAGIC Enable CDF before writing changes. A stable starting version must be recorded.
# COMMAND ----------
from pyspark.sql import functions as F

TABLE = "main.delta_labs.orders_cdf_lab"
source = spark.table("main.delta_labs.orders")
source.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(TABLE)
spark.sql(f"ALTER TABLE {TABLE} SET TBLPROPERTIES (delta.enableChangeDataFeed = true)")
start_version = spark.sql(f"DESCRIBE HISTORY {TABLE}").agg(F.max('version')).first()[0]
print('Capture changes after version:', start_version)

# COMMAND ----------
spark.sql(f"UPDATE {TABLE} SET status='SHIPPED', updated_at=TIMESTAMP'2026-01-06 09:00:00' WHERE order_id=1001")
spark.sql(f"DELETE FROM {TABLE} WHERE status='CANCELLED'")
end_version = spark.sql(f"DESCRIBE HISTORY {TABLE}").agg(F.max('version')).first()[0]
changes = (spark.read.format('delta')
  .option('readChangeFeed','true')
  .option('startingVersion', start_version + 1)
  .option('endingVersion', end_version)
  .table(TABLE))
display(changes.orderBy('_commit_version','order_id'))

# COMMAND ----------
# A downstream current-state replica applies insert/update_postimage as upserts and
# delete as tombstones; it must not treat update_preimage as a new current row.
# This notebook is a batch demonstration; durable version checkpoints and
# idempotent destination commits still need to be implemented for production.
print('CDF event types:')
display(changes.groupBy('_change_type').count())

# Databricks notebook source
# MAGIC %md
# MAGIC ## Explicit schema evolution
# MAGIC I add a `channel` field to a separate sandbox table. Global autoMerge remains off.
# COMMAND ----------
from pyspark.sql import functions as F
base = spark.table("main.delta_labs.orders")
base.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable("main.delta_labs.orders_schema_lab")

# COMMAND ----------
with_channel = (base.limit(1)
  .withColumn("order_id", F.lit(1006).cast("long"))
  .withColumn("channel", F.lit("WEB")))
# The new column is intentional. On a strict table, append without mergeSchema fails.
with_channel.write.format("delta").mode("append").option("mergeSchema", "true").saveAsTable("main.delta_labs.orders_schema_lab")

# COMMAND ----------
print("Schema after evolution:")
spark.table("main.delta_labs.orders_schema_lab").printSchema()
display(spark.sql("DESCRIBE HISTORY main.delta_labs.orders_schema_lab"))

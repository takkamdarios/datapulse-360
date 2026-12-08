# Databricks notebook source
# MAGIC %md
# MAGIC # DataPulse 360 — Bronze ingest
# MAGIC Local precursor: `data.pipelines.bronze_ingest`. Execute in Databricks Free Edition with Unity Catalog when available.
# MAGIC This notebook expects CSV files uploaded under `/FileStore/datapulse/samples/`.

# COMMAND ----------
from datetime import datetime, timezone
from pyspark.sql import functions as F

catalog = "workspace"  # adjust for Free Edition catalog name
schema = "datapulse_bronze"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{schema}")

sample_root = "/FileStore/datapulse/samples"
tables = [
    "applications",
    "license_capacity",
    "license_assignments",
    "incidents",
    "suppliers",
    "contracts",
    "monitoring",
    "security_risks",
]
batch_id = datetime.now(timezone.utc).strftime("dbx-bronze-%Y%m%dT%H%M%SZ")

for name in tables:
    path = f"{sample_root}/{name}.csv"
    df = (
        spark.read.option("header", True).option("inferSchema", True).csv(path)
        .withColumn("_source_system", F.lit("synthetic-generator"))
        .withColumn("_source_file", F.lit(f"{name}.csv"))
        .withColumn("_ingest_batch_id", F.lit(batch_id))
        .withColumn("_ingested_at_utc", F.lit(datetime.now(timezone.utc).isoformat()))
        .withColumn("_record_status", F.lit("ingested"))
    )
    (
        df.write.format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .saveAsTable(f"{catalog}.{schema}.{name}")
    )
    print(name, df.count())

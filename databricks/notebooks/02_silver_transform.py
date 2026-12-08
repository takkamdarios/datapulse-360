# Databricks notebook source
# MAGIC %md
# MAGIC # DataPulse 360 — Silver transform + quarantine

# COMMAND ----------
from pyspark.sql import functions as F

catalog = "workspace"
bronze = f"{catalog}.datapulse_bronze"
silver = f"{catalog}.datapulse_silver"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {silver}")

apps = spark.table(f"{bronze}.applications").dropDuplicates(["application_id"]).filter(F.col("application_id").isNotNull())
apps.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{silver}.applications")
app_ids = [r.application_id for r in apps.select("application_id").collect()]

def refine(name, key, require_app=True):
    df = spark.table(f"{bronze}.{name}")
    good = df.dropDuplicates([key]).filter(F.col(key).isNotNull())
    if require_app and "application_id" in good.columns:
        rejected = good.filter(~F.col("application_id").isin(app_ids))
        good = good.filter(F.col("application_id").isin(app_ids))
        (
            rejected.write.format("delta").mode("overwrite").option("overwriteSchema", "true")
            .saveAsTable(f"{silver}._quarantine_{name}")
        )
    good.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{silver}.{name}")
    print(name, good.count())

refine("license_capacity", "license_capacity_id")
refine("license_assignments", "license_assignment_id")
refine("incidents", "incident_id")
refine("suppliers", "supplier_id", require_app=False)
refine("contracts", "contract_id")
refine("security_risks", "risk_id")
mon = spark.table(f"{bronze}.monitoring").dropDuplicates(["application_id", "observed_at"])
mon = mon.filter(F.col("application_id").isin(app_ids))
mon.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{silver}.monitoring")
print("monitoring", mon.count())

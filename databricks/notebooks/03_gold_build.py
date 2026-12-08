# Databricks notebook source
# MAGIC %md
# MAGIC # DataPulse 360 — Gold KPIs (Spark SQL / Delta)

# COMMAND ----------
from pyspark.sql import functions as F

catalog = "workspace"
silver = f"{catalog}.datapulse_silver"
gold = f"{catalog}.datapulse_gold"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {gold}")

apps = spark.table(f"{silver}.applications")
cap = spark.table(f"{silver}.license_capacity")
asn = spark.table(f"{silver}.license_assignments")
inc = spark.table(f"{silver}.incidents")

apps.select(
    "application_id", "application_name", "department_id", "department_name",
    "owner_id", "criticality", "lifecycle_status", "supplier_id", "hosting_model"
).dropDuplicates(["application_id"]).write.format("delta").mode("overwrite").saveAsTable(f"{gold}.dim_application")

cap_cols = cap.select("application_id", "purchased_seats", "unit_cost_eur").dropDuplicates(["application_id"])
asn_base = asn.drop("unit_cost_eur") if "unit_cost_eur" in asn.columns else asn
lic = asn_base.join(cap_cols, "application_id", "left")

util = (
    lic.groupBy("application_id")
    .agg(
        F.count("license_assignment_id").alias("assigned_licenses"),
        F.sum(F.when(F.col("status") == "active", 1).otherwise(0)).alias("active_licenses"),
        F.sum(F.when(F.col("status") == "inactive_candidate", 1).otherwise(0)).alias("inactive_candidates"),
        F.first("unit_cost_eur").alias("unit_cost_eur"),
        F.first("purchased_seats").alias("purchased_seats"),
    )
    .withColumn(
        "license_utilization_rate",
        F.when(F.col("purchased_seats") > 0, F.col("assigned_licenses") / F.col("purchased_seats")),
    )
    .withColumn("potential_annual_savings_eur", F.round(F.col("inactive_candidates") * F.col("unit_cost_eur"), 2))
)
util.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{gold}.license_utilization")

kpis = spark.createDataFrame(
    [
        (
            apps.count(),
            float(apps.agg(F.sum("annual_cost_eur")).collect()[0][0] or 0.0),
            int(cap.agg(F.sum("purchased_seats")).collect()[0][0] or 0),
            asn.count(),
            asn.filter(F.col("status") == "inactive_candidate").count(),
            inc.count(),
            inc.filter(F.col("status") == "open").count(),
            "EUR",
            "synthetic-eurotrans-fictional",
        )
    ],
    [
        "total_applications",
        "total_annual_application_cost_eur",
        "purchased_licenses",
        "assigned_licenses",
        "inactive_license_candidates",
        "total_incidents",
        "open_incidents",
        "currency",
        "provenance",
    ],
)
kpis.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{gold}.management_kpis")
display(kpis)

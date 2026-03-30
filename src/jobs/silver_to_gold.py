from __future__ import annotations

from pyspark.sql import functions as F

from src.common.config import settings
from src.common.spark import build_spark


def write_trending_products() -> None:
    spark = build_spark("silver-to-gold-trending")
    silver = spark.readStream.format("delta").load(settings.silver_path)

    trending = (
        silver.filter(F.col("event_type") == "purchase")
        .groupBy(F.window("event_ts", "5 minutes"), F.col("product_id"))
        .agg(
            F.count("*").alias("purchase_events"),
            F.round(F.sum(F.col("price")), 2).alias("gross_revenue"),
        )
        .withColumn("window_start", F.col("window.start"))
        .withColumn("window_end", F.col("window.end"))
        .drop("window")
    )

    (
        trending.writeStream.format("delta")
        .option("checkpointLocation", f"{settings.checkpoint_root}/gold_trending_products")
        .outputMode("complete")
        .start(f"{settings.gold_path}/trending_products_5m")
        .awaitTermination()
    )


def write_daily_user_ltv() -> None:
    spark = build_spark("silver-to-gold-ltv")
    silver = spark.read.format("delta").load(settings.silver_path)

    ltv = (
        silver.filter(F.col("event_type") == "purchase")
        .withColumn("event_date", F.to_date("event_ts"))
        .groupBy("event_date", "user_id")
        .agg(F.round(F.sum("price"), 2).alias("daily_revenue"))
        .groupBy("user_id")
        .agg(F.round(F.sum("daily_revenue"), 2).alias("lifetime_value"))
    )

    ltv.write.format("delta").mode("overwrite").save(f"{settings.gold_path}/daily_user_ltv")


if __name__ == "__main__":
    write_trending_products()

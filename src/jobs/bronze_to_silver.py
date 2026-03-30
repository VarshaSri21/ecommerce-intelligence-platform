from __future__ import annotations

from pyspark.sql import functions as F

from src.common.config import settings
from src.common.schemas import event_schema
from src.common.spark import build_spark


def main() -> None:
    spark = build_spark("bronze-to-silver")

    bronze = spark.readStream.format("delta").load(settings.bronze_path)

    silver = (
        bronze.withColumn("json_payload", F.from_json(F.col("payload"), event_schema))
        .select("message_key", "ingest_ts", "json_payload.*")
        .withColumn("price", F.col("price").cast("double"))
        .withColumn("event_ts", F.to_timestamp("event_time", "yyyy-MM-dd HH:mm:ss 'UTC'"))
        .withColumn(
            "event_id",
            F.sha2(
                F.concat_ws(
                    "||",
                    "event_time",
                    "event_type",
                    "product_id",
                    "user_id",
                    "user_session",
                ),
                256,
            ),
        )
        .withColumn("category_parts", F.split(F.coalesce(F.col("category_code"), F.lit("unknown")), "\\."))
        .withColumn("category_l1", F.element_at("category_parts", 1))
        .withColumn("category_l2", F.element_at("category_parts", 2))
        .withColumn("category_l3", F.element_at("category_parts", 3))
        .withWatermark("event_ts", "10 minutes")
        .dropDuplicates(["event_id"])
        .filter(F.col("event_type").isin("view", "cart", "purchase", "remove_from_cart"))
        .filter(F.col("user_id").isNotNull())
        .filter(F.col("product_id").isNotNull())
        .drop("category_parts")
    )

    writer = (
        silver.writeStream.format("delta")
        .option("checkpointLocation", f"{settings.checkpoint_root}/silver_events")
        .outputMode("append")
    )

    if settings.stream_trigger_once:
        writer = writer.trigger(availableNow=True)

    writer.start(settings.silver_path).awaitTermination()


if __name__ == "__main__":
    main()

from __future__ import annotations

from pyspark.sql import functions as F

from src.common.config import settings
from src.common.spark import build_spark


def main() -> None:
    spark = build_spark("stream-to-bronze")

    raw_stream = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", settings.kafka_bootstrap_servers)
        .option("subscribe", settings.kafka_topic)
        .option("startingOffsets", settings.kafka_starting_offsets)
        .load()
    )

    bronze = (
        raw_stream.selectExpr("CAST(key AS STRING) AS message_key", "CAST(value AS STRING) AS payload")
        .withColumn("ingest_ts", F.current_timestamp())
    )

    writer = (
        bronze.writeStream.format("delta")
        .option("checkpointLocation", f"{settings.checkpoint_root}/bronze_events")
        .outputMode("append")
    )

    if settings.stream_trigger_once:
        writer = writer.trigger(availableNow=True)

    writer.start(settings.bronze_path).awaitTermination()


if __name__ == "__main__":
    main()

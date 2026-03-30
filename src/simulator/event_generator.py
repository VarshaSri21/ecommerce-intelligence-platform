from __future__ import annotations

import csv
import json
import time
from collections.abc import Iterator

from kafka import KafkaProducer

from src.common.config import settings


def iter_events() -> Iterator[dict[str, str | None]]:
    with open(settings.source_csv_path, "r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row_number, row in enumerate(reader, start=1):
            clean_row = {key: (value or None) for key, value in row.items()}
            clean_row["source_row_number"] = str(row_number)
            yield clean_row
            max_rows = settings.replay_max_rows or settings.source_max_rows
            if max_rows and row_number >= max_rows:
                break


def main() -> None:
    producer = KafkaProducer(
        bootstrap_servers=settings.kafka_bootstrap_servers,
        value_serializer=lambda payload: json.dumps(payload).encode("utf-8"),
        linger_ms=50,
        acks="all",
    )
    for event in iter_events():
        producer.send(settings.kafka_topic, value=event, key=str(event["user_id"]).encode("utf-8"))
        print(json.dumps(event))
        if settings.replay_sleep_seconds > 0:
            time.sleep(settings.replay_sleep_seconds)


if __name__ == "__main__":
    main()

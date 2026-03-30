from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


def env_flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    kafka_bootstrap_servers: str = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    kafka_topic: str = os.getenv("KAFKA_TOPIC", "ecommerce.events")
    kafka_starting_offsets: str = os.getenv("KAFKA_STARTING_OFFSETS", "earliest")
    source_csv_path: str = os.getenv("SOURCE_CSV_PATH", "data/2019-Nov.csv")
    source_max_rows: int = int(os.getenv("SOURCE_MAX_ROWS", "10000"))
    replay_max_rows: int = int(os.getenv("REPLAY_MAX_ROWS", "10000"))
    replay_sleep_seconds: float = float(os.getenv("REPLAY_SLEEP_SECONDS", "0.02"))
    minio_endpoint: str = os.getenv("MINIO_ENDPOINT", "http://localhost:9000")
    minio_access_key: str = os.getenv("MINIO_ACCESS_KEY", "minio")
    minio_secret_key: str = os.getenv("MINIO_SECRET_KEY", "minio123")
    minio_bucket: str = os.getenv("MINIO_BUCKET", "lakehouse")
    postgres_host: str = os.getenv("POSTGRES_HOST", "127.0.0.1")
    postgres_port: int = int(os.getenv("POSTGRES_PORT", "15433"))
    postgres_db: str = os.getenv("POSTGRES_DB", "ecommerce")
    postgres_user: str = os.getenv("POSTGRES_USER", "postgres")
    postgres_password: str = os.getenv("POSTGRES_PASSWORD", "postgres")
    bronze_path: str = os.getenv("BRONZE_PATH", "s3a://lakehouse/bronze/events")
    silver_path: str = os.getenv("SILVER_PATH", "s3a://lakehouse/silver/events")
    gold_path: str = os.getenv("GOLD_PATH", "s3a://lakehouse/gold")
    checkpoint_root: str = os.getenv("CHECKPOINT_ROOT", "s3a://lakehouse/checkpoints")
    warehouse_schema: str = os.getenv("WAREHOUSE_SCHEMA", "analytics")
    stream_trigger_once: bool = env_flag("STREAM_TRIGGER_ONCE", False)

    @property
    def postgres_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


settings = Settings()

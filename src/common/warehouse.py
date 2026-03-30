from __future__ import annotations

from sqlalchemy import create_engine, text

from src.common.config import settings


def ensure_serving_schema() -> None:
    engine = create_engine(settings.postgres_url)
    with engine.begin() as connection:
        connection.execute(text(f"CREATE SCHEMA IF NOT EXISTS {settings.warehouse_schema}"))
        connection.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS analytics.user_metadata (
                    user_id TEXT PRIMARY KEY,
                    signup_date DATE NOT NULL,
                    acquisition_channel TEXT NOT NULL,
                    loyalty_tier TEXT NOT NULL
                )
                """
            )
        )
        connection.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS analytics.product_metadata (
                    product_id TEXT PRIMARY KEY,
                    category_id TEXT,
                    category_code TEXT,
                    brand TEXT
                )
                """
            )
        )

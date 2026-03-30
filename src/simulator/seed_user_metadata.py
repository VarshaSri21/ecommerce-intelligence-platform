from __future__ import annotations

import csv
import hashlib
from datetime import date, timedelta

from sqlalchemy import create_engine, text

from src.common.config import settings
from src.common.warehouse import ensure_serving_schema


CHANNELS = ["paid_search", "organic", "affiliate", "email", "social"]
TIERS = ["bronze", "silver", "gold", "platinum"]


def stable_pick(options: list[str], value: str) -> str:
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
    return options[int(digest[:8], 16) % len(options)]


def signup_date_for(user_id: str) -> date:
    digest = hashlib.sha256(user_id.encode("utf-8")).hexdigest()
    return date(2019, 1, 1) + timedelta(days=int(digest[8:12], 16) % 365)


def flush_batch(connection, users: list[dict[str, object]], products: list[dict[str, object]]) -> None:
    if users:
        connection.execute(
            text(
                """
                INSERT INTO analytics.user_metadata (
                    user_id, signup_date, acquisition_channel, loyalty_tier
                ) VALUES (
                    :user_id, :signup_date, :acquisition_channel, :loyalty_tier
                )
                ON CONFLICT (user_id) DO NOTHING
                """
            ),
            users,
        )
        users.clear()

    if products:
        connection.execute(
            text(
                """
                INSERT INTO analytics.product_metadata (
                    product_id, category_id, category_code, brand
                ) VALUES (
                    :product_id, :category_id, :category_code, :brand
                )
                ON CONFLICT (product_id) DO NOTHING
                """
            ),
            products,
        )
        products.clear()


def main() -> None:
    ensure_serving_schema()
    engine = create_engine(settings.postgres_url)
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE TABLE analytics.user_metadata"))
        connection.execute(text("TRUNCATE TABLE analytics.product_metadata"))
        users: list[dict[str, object]] = []
        products: list[dict[str, object]] = []

        with open(settings.source_csv_path, "r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            for row_number, row in enumerate(reader, start=1):
                user_id = row["user_id"]
                product_id = row["product_id"]

                if user_id:
                    users.append(
                        {
                            "user_id": user_id,
                            "signup_date": signup_date_for(user_id),
                            "acquisition_channel": stable_pick(CHANNELS, user_id),
                            "loyalty_tier": stable_pick(TIERS, user_id),
                        }
                    )

                if product_id:
                    products.append(
                        {
                            "product_id": product_id,
                            "category_id": row.get("category_id"),
                            "category_code": row.get("category_code"),
                            "brand": row.get("brand"),
                        }
                    )

                if row_number % 5000 == 0:
                    flush_batch(connection, users, products)

                if settings.source_max_rows and row_number >= settings.source_max_rows:
                    break

            flush_batch(connection, users, products)


if __name__ == "__main__":
    main()

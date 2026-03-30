from __future__ import annotations

from pyspark.errors import AnalysisException
from py4j.protocol import Py4JJavaError

from src.common.config import settings
from src.common.spark import build_spark


JDBC_OPTIONS = {
    "user": settings.postgres_user,
    "password": settings.postgres_password,
    "driver": "org.postgresql.Driver",
}


def delta_path_exists(spark, path: str) -> bool:
    try:
        spark.read.format("delta").load(path).limit(1).count()
        return True
    except (Py4JJavaError, AnalysisException):
        return False


def main() -> None:
    spark = build_spark("load-serving-tables")
    ltv = spark.read.format("delta").load(f"{settings.gold_path}/daily_user_ltv")

    ltv.write.mode("overwrite").jdbc(
        url=f"jdbc:postgresql://{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}",
        table=f"{settings.warehouse_schema}.daily_user_ltv",
        properties=JDBC_OPTIONS,
    )

    trending_path = f"{settings.gold_path}/trending_products_5m"
    if delta_path_exists(spark, trending_path):
        trending = spark.read.format("delta").load(trending_path)
        trending.write.mode("overwrite").jdbc(
            url=f"jdbc:postgresql://{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}",
            table=f"{settings.warehouse_schema}.trending_products_5m",
            properties=JDBC_OPTIONS,
        )


if __name__ == "__main__":
    main()

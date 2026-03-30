from __future__ import annotations

import subprocess
from collections.abc import Sequence

import dagster as dg


DOCKER_COMPOSE = ["docker", "compose"]
SPARK_RUNNER_BASE = DOCKER_COMPOSE + ["run", "--rm"]


def run_command(command: Sequence[str], *, context) -> str:
    context.log.info("Running command: %s", " ".join(command))
    completed = subprocess.run(command, check=True, capture_output=True, text=True)
    stdout = completed.stdout.strip()
    stderr = completed.stderr.strip()

    if stdout:
        context.log.info(stdout[-4000:])
    if stderr:
        context.log.info(stderr[-4000:])

    return stdout


def docker_spark_command(*args: str, env: dict[str, str] | None = None) -> list[str]:
    command = [*SPARK_RUNNER_BASE]
    if env:
        for key, value in env.items():
            command.extend(["-e", f"{key}={value}"])
    command.extend(["spark-runner", *args])
    return command


def spark_count_command(path_expr: str, app_name: str) -> list[str]:
    return docker_spark_command(
        "python",
        "-c",
        (
            "from src.common.spark import build_spark; "
            "from src.common.config import settings; "
            f"spark=build_spark('{app_name}'); "
            f"print(spark.read.format('delta').load({path_expr}).count()); "
            "spark.stop()"
        ),
    )


@dg.asset(group_name="orchestration")
def local_infra(context) -> dg.MaterializeResult:
    run_command([*DOCKER_COMPOSE, "up", "-d"], context=context)
    return dg.MaterializeResult(metadata={"services": ["kafka", "minio", "postgres", "spark-runner"]})


@dg.asset(group_name="orchestration", deps=[local_infra])
def reset_dev_state(context) -> dg.MaterializeResult:
    run_command(
        [
            "docker",
            "run",
            "--rm",
            "--network",
            "project_default",
            "--entrypoint",
            "/bin/sh",
            "minio/mc:RELEASE.2025-01-17T23-25-50Z",
            "-c",
            "mc alias set local http://minio:9000 minio minio123 >/dev/null "
            "&& mc mb --ignore-existing local/lakehouse >/dev/null "
            "&& mc rm --recursive --force local/lakehouse/bronze >/dev/null 2>&1 || true "
            "&& mc rm --recursive --force local/lakehouse/silver >/dev/null 2>&1 || true "
            "&& mc rm --recursive --force local/lakehouse/gold >/dev/null 2>&1 || true "
            "&& mc rm --recursive --force local/lakehouse/checkpoints >/dev/null 2>&1 || true",
        ],
        context=context,
    )
    run_command(
        [
            "docker",
            "exec",
            "kafka",
            "/opt/kafka/bin/kafka-topics.sh",
            "--bootstrap-server",
            "kafka:19092",
            "--delete",
            "--if-exists",
            "--topic",
            "ecommerce.events",
        ],
        context=context,
    )
    run_command(
        [
            "docker",
            "exec",
            "kafka",
            "/opt/kafka/bin/kafka-topics.sh",
            "--bootstrap-server",
            "kafka:19092",
            "--create",
            "--if-not-exists",
            "--topic",
            "ecommerce.events",
            "--partitions",
            "6",
            "--replication-factor",
            "1",
        ],
        context=context,
    )
    run_command(
        [
            "docker",
            "exec",
            "postgres",
            "psql",
            "-U",
            "postgres",
            "-d",
            "ecommerce",
            "-c",
            "DROP TABLE IF EXISTS analytics.daily_user_ltv; DROP TABLE IF EXISTS analytics.trending_products_5m;",
        ],
        context=context,
    )
    return dg.MaterializeResult(metadata={"state": "cleared bronze/silver/gold/checkpoints and serving tables"})


@dg.asset(group_name="bootstrap", deps=[reset_dev_state])
def seed_user_metadata(context) -> dg.MaterializeResult:
    run_command(docker_spark_command("python", "-m", "src.simulator.seed_user_metadata"), context=context)
    return dg.MaterializeResult(metadata={"tables": ["analytics.user_metadata", "analytics.product_metadata"]})


@dg.asset(group_name="bootstrap", deps=[seed_user_metadata])
def replay_source_events(context) -> dg.MaterializeResult:
    run_command(
        docker_spark_command(
            "python",
            "-m",
            "src.simulator.event_generator",
        ),
        context=context,
    )
    return dg.MaterializeResult(metadata={"topic": "ecommerce.events", "replay_rows": 10000})


@dg.asset(group_name="streaming", deps=[replay_source_events])
def bronze_events(context) -> dg.MaterializeResult:
    run_command(
        docker_spark_command(
            "python",
            "-m",
            "src.jobs.stream_to_bronze",
            env={"STREAM_TRIGGER_ONCE": "1"},
        ),
        context=context,
    )
    count = run_command(
        spark_count_command("settings.bronze_path", "dagster-bronze-count"),
        context=context,
    ).splitlines()[-1]
    return dg.MaterializeResult(metadata={"path": "bronze/events", "row_count": int(count)})


@dg.asset(group_name="streaming", deps=[bronze_events])
def silver_events(context) -> dg.MaterializeResult:
    run_command(
        docker_spark_command(
            "python",
            "-m",
            "src.jobs.bronze_to_silver",
            env={"STREAM_TRIGGER_ONCE": "1"},
        ),
        context=context,
    )
    count = run_command(
        spark_count_command("settings.silver_path", "dagster-silver-count"),
        context=context,
    ).splitlines()[-1]
    return dg.MaterializeResult(metadata={"path": "silver/events", "row_count": int(count)})


@dg.asset(group_name="batch", deps=[silver_events])
def daily_user_ltv(context) -> dg.MaterializeResult:
    run_command(
        docker_spark_command(
            "python",
            "-c",
            "from src.jobs.silver_to_gold import write_daily_user_ltv; write_daily_user_ltv()",
        ),
        context=context,
    )
    count = run_command(
        spark_count_command("f'{settings.gold_path}/daily_user_ltv'", "dagster-gold-count"),
        context=context,
    ).splitlines()[-1]
    return dg.MaterializeResult(metadata={"path": "gold/daily_user_ltv", "row_count": int(count)})


@dg.asset(group_name="serving", deps=[daily_user_ltv])
def load_serving_tables(context) -> dg.MaterializeResult:
    run_command(docker_spark_command("python", "-m", "src.jobs.load_serving_tables"), context=context)
    count = run_command(
        [
            "docker",
            "exec",
            "postgres",
            "psql",
            "-U",
            "postgres",
            "-d",
            "ecommerce",
            "-t",
            "-A",
            "-c",
            "select count(*) from analytics.daily_user_ltv;",
        ],
        context=context,
    ).splitlines()[-1]
    return dg.MaterializeResult(metadata={"table": "analytics.daily_user_ltv", "row_count": int(count)})


@dg.asset_check(asset=bronze_events, description="Bronze Delta table should contain replayed source rows.")
def bronze_has_rows(context) -> dg.AssetCheckResult:
    count = int(run_command(spark_count_command("settings.bronze_path", "dagster-bronze-check"), context=context).splitlines()[-1])
    return dg.AssetCheckResult(passed=count > 0, metadata={"row_count": count})


@dg.asset_check(asset=silver_events, description="Silver Delta table should contain purchase events after filtering and deduplication.")
def silver_has_purchase_events(context) -> dg.AssetCheckResult:
    command = docker_spark_command(
        "python",
        "-c",
        (
            "from src.common.spark import build_spark; "
            "from src.common.config import settings; "
            "from pyspark.sql import functions as F; "
            "spark=build_spark('dagster-silver-purchase-check'); "
            "df=spark.read.format('delta').load(settings.silver_path); "
            "print(df.filter(F.col('event_type') == 'purchase').count()); "
            "spark.stop()"
        ),
    )
    count = int(run_command(command, context=context).splitlines()[-1])
    return dg.AssetCheckResult(passed=count > 0, metadata={"purchase_events": count})


@dg.asset_check(asset=daily_user_ltv, description="Gold LTV output should contain rows for purchasing users.")
def gold_ltv_has_rows(context) -> dg.AssetCheckResult:
    count = int(
        run_command(
            spark_count_command("f'{settings.gold_path}/daily_user_ltv'", "dagster-gold-ltv-check"),
            context=context,
        ).splitlines()[-1]
    )
    return dg.AssetCheckResult(passed=count > 0, metadata={"row_count": count})


@dg.asset_check(asset=load_serving_tables, description="Serving table row count should match the gold LTV row count.")
def serving_matches_gold(context) -> dg.AssetCheckResult:
    gold_count = int(
        run_command(
            spark_count_command("f'{settings.gold_path}/daily_user_ltv'", "dagster-serving-gold-check"),
            context=context,
        ).splitlines()[-1]
    )
    serving_count = int(
        run_command(
            [
                "docker",
                "exec",
                "postgres",
                "psql",
                "-U",
                "postgres",
                "-d",
                "ecommerce",
                "-t",
                "-A",
                "-c",
                "select count(*) from analytics.daily_user_ltv;",
            ],
            context=context,
        ).splitlines()[-1]
    )
    return dg.AssetCheckResult(
        passed=gold_count == serving_count and serving_count > 0,
        metadata={"gold_rows": gold_count, "serving_rows": serving_count},
    )


dev_asset_job = dg.define_asset_job(
    name="dev_asset_job",
    selection=dg.AssetSelection.assets(
        local_infra,
        reset_dev_state,
        seed_user_metadata,
        replay_source_events,
        bronze_events,
        silver_events,
        daily_user_ltv,
        load_serving_tables,
    ),
)


defs = dg.Definitions(
    assets=[
        local_infra,
        reset_dev_state,
        seed_user_metadata,
        replay_source_events,
        bronze_events,
        silver_events,
        daily_user_ltv,
        load_serving_tables,
    ],
    asset_checks=[
        bronze_has_rows,
        silver_has_purchase_events,
        gold_ltv_has_rows,
        serving_matches_gold,
    ],
    jobs=[dev_asset_job],
)

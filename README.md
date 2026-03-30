# Real-Time Multi-Cloud E-Commerce Intelligence Platform

Portfolio project for a data engineer with 5 years of experience. The platform demonstrates streaming ingestion, medallion lakehouse modeling, orchestration, data quality, and an AWS migration path using a Kaggle e-commerce events dataset as the primary source.

## Architecture

### Local-first stack

- `Kafka` for event ingestion
- `PySpark` + `Delta Lake` for stream and batch processing
- `MinIO` as local S3-compatible object storage
- `PostgreSQL` for serving tables and reference data
- `Dagster` for orchestration and checks
- `dbt` for analytics modeling and warehouse tests

### Data flow

1. `data/2019-Nov.csv` provides the Kaggle source data.
2. `src/simulator/event_generator.py` replays CSV rows into Kafka at a controllable rate.
3. `src/simulator/seed_user_metadata.py` derives user and product metadata from the CSV into PostgreSQL.
4. `src/jobs/stream_to_bronze.py` reads Kafka and lands raw JSON into the Bronze Delta table.
5. `src/jobs/bronze_to_silver.py` enforces schema, removes duplicates, and derives normalized Silver records.
6. `src/jobs/silver_to_gold.py` builds Gold aggregates such as `daily_user_ltv`.
7. `src/jobs/load_serving_tables.py` loads Gold outputs into PostgreSQL.
8. `Dagster` orchestrates the local development run and exposes quality checks.

## Project goals

- Demonstrate event-driven and batch-style data engineering in one platform.
- Show schema enforcement, deduplication, and data quality checks.
- Showcase orchestration and operability instead of a manual script chain.
- Keep the local stack runnable while preserving an AWS deployment path.

## Repository layout

```text
.
|-- conf/
|   `-- kafka/
|-- dagster_home/
|   `-- workspace.yaml
|-- data/
|-- dbt/
|   `-- ecommerce_intelligence/
|-- docs/
|   |-- architecture.md
|   `-- demo_queries.sql
|-- infra/
|   `-- terraform/aws
|-- src/
|   |-- common/
|   |-- jobs/
|   |-- orchestration/
|   `-- simulator/
|-- .env.example
|-- docker-compose.yml
|-- Dockerfile.spark
|-- Makefile
|-- pyproject.toml
`-- README.md
```

## Quick start

1. Clone the repository.
2. Create `.env` from `.env.example`.
3. Download the Kaggle source file and place it at `data/2019-Nov.csv`.
4. Create a Python virtual environment and install the project with `pip install -e .[dev]`.
5. Start local dependencies with `docker compose up -d`.
6. The default dev configuration processes only `10,000` rows through `SOURCE_MAX_ROWS=10000` and `REPLAY_MAX_ROWS=10000`.
7. Launch Dagster with:
   - `dagster dev -m src.orchestration.definitions`
8. Materialize the `dev_asset_job` flow from the Dagster UI.

If you want to run the same Dagster flow directly from the terminal:

- `make dagster-run-dev`

If `make` is not available on Windows:

- `.\.venv\Scripts\python.exe -c "from src.orchestration.definitions import defs; result = defs.get_job_def('dev_asset_job').execute_in_process(); print(result.success)"`

## Dagster dev flow

The local Dagster flow is executable end to end for development. It performs the following steps in order:

1. Starts local Docker services.
2. Resets the local lakehouse state, checkpoints, and serving tables.
3. Seeds user and product metadata from the Kaggle CSV.
4. Replays the first `10,000` events into Kafka.
5. Runs Bronze in bounded `availableNow` mode.
6. Runs Silver in bounded `availableNow` mode.
7. Builds Gold `daily_user_ltv`.
8. Loads the serving table into PostgreSQL.

This keeps the streaming architecture for the project while giving Dagster a deterministic, demo-friendly local execution path.

## Dagster checks

Phase 1 includes Dagster asset checks for the core pipeline outputs:

- Bronze row count is greater than zero.
- Silver contains purchase events after transformation.
- Gold `daily_user_ltv` contains rows.
- PostgreSQL serving row count matches the Gold row count.

These checks can be run from the Dagster UI after materialization and give the project a more production-shaped demo story than raw scripts alone.

## Demo scenarios

- Daily batch user lifetime value computation.
- Kafka replay into Bronze and Silver Delta tables.
- End-to-end validation from raw source to serving tables.
- Dagster-driven local orchestration with observable checks.

## Demo queries

Sample SQL queries for screenshots or walkthroughs live in:

- `docs/demo_queries.sql`

## Source data

- Primary source: `data/2019-Nov.csv`
- Origin: Kaggle e-commerce behavior dataset
- Core fields:
  - `event_time`
  - `event_type`
  - `product_id`
  - `category_id`
  - `category_code`
  - `brand`
  - `price`
  - `user_id`
  - `user_session`

The replay job treats the CSV as an event log and publishes each row as a Kafka message so the rest of the platform still demonstrates streaming architecture.

### Dataset setup

- The full Kaggle CSV is not committed to GitHub.
- After cloning the repository, download the source dataset manually from Kaggle:
  `https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store`
- This project uses only the `2019-Nov.csv` file from that dataset.
- Place `2019-Nov.csv` at `data/2019-Nov.csv`.
- The local development flow uses only the first `10,000` rows by default, even though the full source file is much larger.

## Development mode

The repository is tuned for development against the first `10,000` rows of the Kaggle source so you can validate the pipeline quickly. Both the Kafka replay job and the reference-data seeding job respect the row-limit settings in `.env`.

## Why Spark runs in Docker

On Windows, local PySpark often requires extra Hadoop tooling such as `winutils.exe`. This repository avoids that host-specific dependency by running Spark jobs inside a Linux container, while Kafka, MinIO, and PostgreSQL remain available through Docker Compose networking.

## AWS migration path

- Replace MinIO with `S3`.
- Replace local Kafka with `MSK` or `Confluent Cloud`.
- Run Spark jobs on `EMR Serverless`, `AWS Glue`, or `EKS`.
- Move Dagster to `ECS/Fargate` or a managed deployment.
- Keep dbt models but target `Redshift` or `Snowflake`.

## Resume framing

Example bullet:

`Engineered a local-first lakehouse platform using Kafka, PySpark, Delta Lake, Dagster, dbt, and Terraform to replay Kaggle e-commerce events into Bronze/Silver/Gold datasets and PostgreSQL serving tables for customer LTV analytics.`

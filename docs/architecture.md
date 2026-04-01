# Architecture Notes

## Why I built it this way

- I wanted the platform to separate ingestion, curation, and serving concerns clearly.
- I included both streaming and batch paths because that mirrors real production systems more closely than a single-mode pipeline.
- I treated checkpoints, schema control, tests, and infra definitions as part of the project, not afterthoughts.
- I kept the platform runnable locally while preserving a realistic AWS upgrade path.

## Core datasets

### Event stream

The source stream is replayed from the Kaggle `2019-Nov.csv` event log.

Raw fields:

- `event_time`
- `event_type`
- `product_id`
- `category_id`
- `category_code`
- `brand`
- `price`
- `user_id`
- `user_session`

Derived in silver:

- `event_ts`
- `event_id`
- `category_l1`
- `category_l2`
- `category_l3`
- `ingest_ts`

### User metadata

User and product reference data are derived from the Kaggle CSV and written to PostgreSQL. Additional portfolio-oriented fields such as `signup_date`, `acquisition_channel`, and `loyalty_tier` are synthesized deterministically so the downstream serving layer has richer dimensions.

## Medallion model

### Bronze

- Raw Kafka payload
- Append-only
- Minimal transformation

### Silver

- Parsed schema
- Deduplicated by a hashed business key
- Filtered to supported event types
- Typed `price` and derived category levels

### Gold

- `daily_user_ltv`

## Dagster local orchestration

The local Dagster `dev_asset_job` is the way I run the pipeline in development. It is deterministic and bounded rather than a permanently running stream topology. It:

1. Starts Docker services.
2. Resets MinIO lakehouse paths, checkpoints, Kafka topic state, and serving tables.
3. Seeds metadata tables.
4. Replays the first `10,000` source rows to Kafka.
5. Runs Bronze and Silver in `availableNow` mode.
6. Builds Gold `daily_user_ltv`.
7. Loads serving tables into PostgreSQL.

This gives me a repeatable local demo path while preserving the architectural shape of a streaming platform.

## Phase 1 validation

I validated the local pipeline end to end with these development counts:

- Bronze rows: `10,000`
- Silver rows: `10,000`
- Silver purchase events: `102`
- Gold `daily_user_ltv` rows: `79`
- PostgreSQL `analytics.daily_user_ltv` rows: `79`

## AWS mapping

| Local | AWS |
| --- | --- |
| MinIO | S3 |
| Kafka container | MSK |
| Local Spark submit | EMR Serverless / Glue |
| PostgreSQL | RDS PostgreSQL |
| Dagster local | ECS/Fargate |

## Future plan

In the next phase, I plan to:

- Add more Gold models beyond `daily_user_ltv`.
- Introduce a lightweight dashboard or presentation layer.
- Expand infrastructure-as-code coverage for AWS deployment.
- Strengthen data quality checks and operational monitoring.

# Architecture Notes

## Why this project signals mid-senior data engineering experience

- The platform separates ingestion, curation, and serving concerns.
- It includes both streaming and batch paths, which mirrors real production systems.
- It captures operational concerns such as checkpoints, schema control, tests, and infra definitions.
- It keeps local developer ergonomics while preserving a realistic AWS upgrade path.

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

The local Dagster `dev_asset_job` is a deterministic, bounded development flow rather than a permanently running stream topology. It:

1. Starts Docker services.
2. Resets MinIO lakehouse paths, checkpoints, Kafka topic state, and serving tables.
3. Seeds metadata tables.
4. Replays the first `10,000` source rows to Kafka.
5. Runs Bronze and Silver in `availableNow` mode.
6. Builds Gold `daily_user_ltv`.
7. Loads serving tables into PostgreSQL.

This gives the project a repeatable local demo path while preserving the architectural shape of a streaming platform.

## Phase 1 validation

The local pipeline has been validated end to end with these development counts:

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

# E-Commerce Intelligence Platform

## Slide 1 - Title
- Real-Time E-Commerce Intelligence Platform
- End-to-end local-first data engineering project
- Varsha Sri Madhusudhanan

## Slide 2 - Project Overview
- Demonstrates an end-to-end data engineering solution using Kafka, PySpark, Delta Lake, Dagster, MinIO, and PostgreSQL
- Replays raw e-commerce events from Kaggle into a streaming-style pipeline
- Curates Bronze, Silver, and Gold datasets and exposes serving-ready analytics outputs
- Preserves a realistic AWS migration path after local validation

## Slide 3 - Solution Architecture
- Source: Kaggle `2019-Nov.csv`
- Replay layer: Kafka
- Processing layer: Spark on Docker
- Storage layer: MinIO Delta Lake + PostgreSQL
- Orchestration layer: Dagster

## Slide 4 - Source and Ingestion
- Source dataset: Kaggle multi-category store e-commerce behavior data
- This project uses only `2019-Nov.csv`
- Replay service publishes each CSV row to Kafka
- Kafka acts as the event ingestion layer for downstream processing

## Slide 5 - Bronze Layer
- Bronze captures raw Kafka payloads as append-only Delta data
- Minimal transformation preserves source fidelity
- Supports reproducibility and downstream debugging

## Slide 6 - Silver Layer
- Parses JSON into typed columns
- Casts `price` correctly
- Derives `event_ts`, `event_id`, and category hierarchy
- Filters to supported events and removes duplicates

## Slide 7 - Gold Layer
- Builds `daily_user_ltv`
- Converts event-level activity into business-facing metrics
- Produces analytics-ready data for the serving layer

## Slide 8 - Serving Layer
- Loads Gold output into PostgreSQL
- Exposes `analytics.daily_user_ltv`
- Enables SQL-based demo queries and downstream reporting

## Slide 9 - Dagster Orchestration
- Starts local infra
- Resets Kafka, MinIO, checkpoints, and serving tables
- Seeds metadata
- Replays 10k rows
- Runs Bronze and Silver in bounded mode
- Builds Gold and loads serving outputs

## Slide 10 - Why Spark Runs in Docker
- Avoids Windows-specific Hadoop issues
- Makes the runtime reproducible
- Keeps the local environment closer to production-style execution

## Slide 11 - Validation Results
- Bronze rows: `10,000`
- Silver rows: `10,000`
- Purchase events: `102`
- Gold `daily_user_ltv` rows: `79`
- PostgreSQL serving rows: `79`

## Slide 12 - Data Quality and Checks
- Dagster asset checks validate Bronze, Silver, Gold, and serving outputs
- Confirms row presence and serving/gold consistency
- Supports a more production-shaped demo

## Slide 13 - AWS Migration Path
- MinIO -> S3
- Kafka container -> MSK
- Local Spark -> EMR Serverless / Glue
- PostgreSQL -> RDS PostgreSQL
- Dagster local -> ECS / Fargate

## Slide 14 - Key Highlights
- Local-first but cloud-ready architecture
- Streaming plus batch in one project
- Deterministic orchestration with reproducible dev runs
- A stronger project story for data engineering interviews

## Slide 15 - Conclusion and Next Steps
- Phase 1 is complete and validated
- Next steps: more Gold models, dashboard layer, AWS deployment

## Slide 16 - Thank You
- Questions

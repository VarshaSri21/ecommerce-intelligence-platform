bootstrap:
	pip install -e .[dev]

infra-up:
	docker compose up -d

dev-info:
	@echo SOURCE_MAX_ROWS=10000
	@echo REPLAY_MAX_ROWS=10000

seed-users:
	python -m src.simulator.seed_user_metadata

replay-events:
	python -m src.simulator.event_generator

stream-bronze:
	python -m src.jobs.stream_to_bronze

stream-silver:
	python -m src.jobs.bronze_to_silver

batch-ltv:
	python -m -c "from src.jobs.silver_to_gold import write_daily_user_ltv; write_daily_user_ltv()"

serve-gold:
	python -m src.jobs.load_serving_tables

spark-build:
	docker compose build spark-runner

docker-stream-bronze:
	docker compose run --rm spark-runner python -m src.jobs.stream_to_bronze

docker-stream-silver:
	docker compose run --rm spark-runner python -m src.jobs.bronze_to_silver

docker-batch-ltv:
	docker compose run --rm spark-runner python -c "from src.jobs.silver_to_gold import write_daily_user_ltv; write_daily_user_ltv()"

docker-serve-gold:
	docker compose run --rm spark-runner python -m src.jobs.load_serving_tables

dagster:
	dagster dev -m src.orchestration.definitions

dagster-run-dev:
	.\.venv\Scripts\python.exe -c "from src.orchestration.definitions import defs; result = defs.get_job_def('dev_asset_job').execute_in_process(); print(result.success)"

dbt-run:
	dbt run --project-dir dbt/ecommerce_intelligence --profiles-dir dbt/ecommerce_intelligence

dbt-test:
	dbt test --project-dir dbt/ecommerce_intelligence --profiles-dir dbt/ecommerce_intelligence

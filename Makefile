.PHONY: db_up db_down db_migrations db_initial_setup start_server test_unit test_integration test

db_up:
	docker compose up -d db

db_down:
	docker compose down

db_migrations:
	uv run python scripts/apply_migrations.py

db_initial_setup: db_up
	@echo "Waiting for Postgres..."
	@sleep 2
	$(MAKE) db_migrations

start_server:
	uv run uvicorn py_url_shortner_diplomat.main:app --reload

test_unit:
	uv run pytest tests/unit -v

test_integration:
	uv run pytest tests/integration -v -rs

lint:
	uv run ruff check src tests --fix

format:
	uv run ruff format

test: lint format test_unit test_integration

docker_build:
	docker build -t shortener:local .

docker_run:
	docker run --rm --name shortener-app -p 8000:8000 \
		-e ENV=prod \
		-e BASE_URL=http://localhost:8000/ \
		-e POSTGRES_USER=shortener \
		-e POSTGRES_PASSWORD=shortener \
		-e POSTGRES_DB=shortener \
		-e POSTGRES_ENV=host.docker.internal \
		-e POSTGRES_PORT=5432 \
		shortener:local

docker_stop:
	-docker stop shortener-app
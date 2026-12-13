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

test: test_unit test_integration

.PHONY: run seed reset-db reset-db-volume reset-db-schema reset-db-full
run:
	uv run python -m uvicorn features.main:app --reload --host 0.0.0.0 --port 8000

seed:
	uv run python scripts/seed_data.py $${USER_COUNT:-50000} $${POST_COUNT:-10000000}

# Reset database - use: make reset-db [MODE=volume|schema|full]
reset-db:
	./scripts/reset_db.sh $${MODE:-volume}

reset-db-volume:
	./scripts/reset_db.sh volume

reset-db-schema:
	./scripts/reset_db.sh schema

reset-db-full:
	./scripts/reset_db.sh full

# Alembic migrations
.PHONY: migrate migrate-revision migrate-up migrate-down
migrate:
	uv run alembic upgrade head

migrate-revision:
	uv run alembic revision --autogenerate -m "$${MSG:-schema change}"

migrate-up:
	uv run alembic upgrade head

migrate-down:
	uv run alembic downgrade -1

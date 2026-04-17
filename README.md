# Features API

A Python FastAPI server with PostgreSQL, managed with [uv](https://docs.astral.sh/uv/).

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
- PostgreSQL (see [Database setup](#database-setup) below)

## Setup

```bash
cd features
uv sync
cp .env.example .env   # Default works with Docker/Postgres below
```

### Database setup

**Option A: Docker** (recommended)

```bash
docker compose up -d
```

**Option B: Homebrew**

```bash
brew install postgresql@16
brew services start postgresql@16
createdb features
# Default .env uses postgres:postgres - you may need to create that user:
# psql postgres -c "CREATE USER postgres WITH PASSWORD 'postgres' SUPERUSER;"
# psql postgres -c "CREATE DATABASE features OWNER postgres;"
```

## Run

```bash
make run
# or
uv run python -m uvicorn features.main:app --reload --host 0.0.0.0 --port 8000
```

### Reset database (dev)

```bash
make reset-db-volume   # Remove volume, start fresh
make reset-db-schema   # Drop schema in running DB
make reset-db-full     # Volume reset + recreate tables
```

### Migrations (Alembic)

```bash
make migrate-revision MSG="describe change"   # Generate migration
make migrate                                 # Apply migrations
```

See [docs/MIGRATIONS.md](docs/MIGRATIONS.md) for full workflow.

## Endpoints

- `GET /` - API info
- `GET /health` - Basic health check
- `GET /health/db` - Database connectivity check
- `GET /items` - List items
- `POST /items` - Create item (body: `{"name": "..."}`)
- `GET /docs` - OpenAPI/Swagger UI

## Project Structure

```
features/
├── pyproject.toml      # uv/pip dependencies
├── .env.example        # Environment template
├── src/
│   └── features/
│       ├── __init__.py
│       ├── main.py     # FastAPI app
│       ├── config.py   # Pydantic settings
│       ├── database.py # Async SQLAlchemy
│       └── models.py   # Example Item model
```

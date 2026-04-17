#!/usr/bin/env bash
# Reset PostgreSQL database for the features app.
# Run from project root: ./scripts/reset_db.sh [volume|schema|full]
#
# Options:
#   volume  - Stop container, remove volume, start fresh (loses all data)
#   schema  - Drop and recreate public schema in running DB (loses all data)
#   full    - volume + start app to recreate tables (one-step reset + init)

set -e

cd "$(dirname "$0")/.."
COMPOSE="docker compose"

case "${1:-volume}" in
  volume)
    echo "Stopping postgres and removing volume..."
    $COMPOSE down -v
    echo "Starting fresh postgres..."
    $COMPOSE up -d
    echo "Done. Start the app to create tables: make run"
    ;;
  schema)
    echo "Dropping and recreating public schema..."
    docker exec -i features-postgres psql -U postgres -d features <<'SQL'
DROP SCHEMA public CASCADE;
CREATE SCHEMA public;
GRANT ALL ON SCHEMA public TO postgres;
GRANT ALL ON SCHEMA public TO public;
SQL
    echo "Done. Restart the app to create tables: make run"
    ;;
  full)
    echo "Full reset: volume + recreate tables..."
    $COMPOSE down -v
    $COMPOSE up -d
    echo "Waiting for postgres to be ready..."
    sleep 3
    echo "Starting app to run create_all..."
    uv run python -c "
import asyncio
from features.database import Base, engine
from features import models  # noqa: F401
async def init():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()
asyncio.run(init())
"
    echo "Done. Tables created. Run 'make run' to start the server."
    ;;
  *)
    echo "Usage: $0 [volume|schema|full]"
    echo ""
    echo "  volume  - Stop container, remove volume, start fresh"
    echo "  schema  - Drop schema in running DB (container keeps running)"
    echo "  full    - volume + auto-create tables via create_all"
    exit 1
    ;;
esac

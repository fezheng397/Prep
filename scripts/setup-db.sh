#!/usr/bin/env bash
# Setup local PostgreSQL for the features app
# Uses Docker if available, otherwise Homebrew PostgreSQL

set -e

echo "=== Features DB Setup ==="

if command -v docker &>/dev/null; then
  echo "Using Docker..."
  cd "$(dirname "$0")/.."
  docker compose up -d
  echo ""
  echo "PostgreSQL is running. Connection: postgresql://postgres:postgres@localhost:5432/features"
  echo "Test: curl http://localhost:8000/health/db (after starting the app)"
  exit 0
fi

if command -v brew &>/dev/null; then
  echo "Docker not found. Using Homebrew PostgreSQL..."
  brew install postgresql@16 2>/dev/null || brew install postgresql
  brew services start postgresql@16 2>/dev/null || brew services start postgresql

  # Wait for postgres to be ready
  sleep 2

  # Create user and database (Homebrew default user is current OS user)
  CURRENT_USER=$(whoami)
  psql postgres -tAc "SELECT 1 FROM pg_roles WHERE rolname='postgres'" | grep -q 1 || \
    createuser -s postgres 2>/dev/null || true

  psql -U postgres -tc "SELECT 1 FROM pg_database WHERE datname='features'" | grep -q 1 || \
    createdb -U postgres features 2>/dev/null || \
    createdb features 2>/dev/null || true

  # Set password for postgres user (needed for app connection)
  psql -U postgres -c "ALTER USER postgres WITH PASSWORD 'postgres';" 2>/dev/null || true

  echo ""
  echo "PostgreSQL is running. If connection fails, try:"
  echo "  DATABASE_URL=postgresql+asyncpg://$CURRENT_USER@localhost:5432/features"
  echo "  (Add to .env - Homebrew often uses peer auth, no password)"
  exit 0
fi

echo "Please install either:"
echo "  1. Docker: https://docs.docker.com/get-docker/"
echo "     Then run: docker compose up -d"
echo "  2. PostgreSQL via Homebrew: brew install postgresql@16"
exit 1

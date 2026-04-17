# Database Migrations with Alembic

Use Alembic to apply schema changes to your database in a versioned, reversible way.

## Quick reference

| Command | Description |
|---------|-------------|
| `make migrate-revision MSG="add column"` | Generate a new migration from model changes |
| `make migrate` or `make migrate-up` | Apply all pending migrations |
| `make migrate-down` | Roll back the last migration |

## Workflow for model changes

1. **Edit your models** in `src/features/models.py` (add column, new table, etc.).

2. **Generate a migration:**
   ```bash
   make migrate-revision MSG="add bio column to users"
   ```
   Or directly:
   ```bash
   uv run alembic revision --autogenerate -m "add bio column to users"
   ```

3. **Review the generated file** in `alembic/versions/`. Autogenerate can miss:
   - Data migrations (moving/transforming data)
   - Index/constraint renames
   - Some enum or type changes
   
   Edit the migration file if needed.

4. **Apply the migration:**
   ```bash
   make migrate
   ```

## Reset database (dev only)

When you want a clean slate and don't care about data:

| Command | What it does |
|---------|--------------|
| `make reset-db-volume` | Stop postgres, remove volume, start fresh |
| `make reset-db-schema` | Drop schema in running DB (keeps container) |
| `make reset-db-full` | Volume reset + recreate tables via create_all |

Then run migrations from scratch if needed:
```bash
make reset-db-volume
make migrate  # if you have migrations
# or start the app (create_all runs on startup for local dev)
make run
```

## Manual commands

```bash
uv run alembic upgrade head      # Apply all
uv run alembic downgrade -1      # Roll back one
uv run alembic current           # Show current revision
uv run alembic history           # List all revisions
uv run alembic upgrade <revision>  # Upgrade to specific revision
```

## Production notes

- Run migrations before deploying new code that expects schema changes.
- Consider running migrations in a separate CI/CD step or init container.
- Avoid `create_all` in production; rely on migrations for schema.

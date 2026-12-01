set dotenv-load := false

compose_dev := "docker compose -f docker-compose.yml -f compose.dev.yml"

# List the available recipes
default:
    @just --list

# Install every workspace package and the dev tools
setup:
    uv sync --all-packages

# Start the local PostgreSQL container and wait until it is ready
db:
    {{compose_dev}} up -d --wait db

# Stop the local PostgreSQL container (data is kept)
db-stop:
    {{compose_dev}} stop db

# Run the development server (optionally on another port: `just dev 8001`)
dev port="8000": db
    cd apps/portal && uv run --env-file ../../.env python manage.py runserver {{port}}

# Run any manage.py command, e.g. `just manage migrate`
manage *args:
    cd apps/portal && uv run --env-file ../../.env python manage.py {{args}}

# Load the reason-code master list (creates missing entries; never overwrites)
import-codes *args:
    just manage import_reason_codes --categories data/reason_categories.csv --codes data/reason_codes.csv {{args}}

# Run the test suite
test *args: db
    uv run --env-file .env pytest {{args}}

# Lint and format check, same as CI
lint:
    uv run ruff check .
    uv run ruff format --check .

# Auto-fix lint issues and format the code
fmt:
    uv run ruff check --fix .
    uv run ruff format .

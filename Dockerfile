FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    # Run the virtualenv directly; `uv run` would re-sync at start-up
    PATH="/app/.venv/bin:$PATH"

RUN useradd --create-home appuser
WORKDIR /app

# Dependencies first, for layer caching: only the lockfile and package metadata.
COPY pyproject.toml uv.lock ./
COPY apps/portal/pyproject.toml apps/portal/pyproject.toml
COPY libs/plantcore/pyproject.toml libs/plantcore/pyproject.toml
RUN uv sync --locked --no-dev --package portal --no-install-workspace

# Then the code. plantcore is installed as a regular (non-editable) package.
COPY . .
RUN uv sync --locked --no-dev --package portal --no-editable

WORKDIR /app/apps/portal
# collectstatic only needs importable settings, so build-only values are fine here.
RUN DJANGO_SETTINGS_MODULE=config.settings.prod DJANGO_SECRET_KEY=build-only-not-secret \
    python manage.py collectstatic --noinput

USER appuser
EXPOSE 8000
ENTRYPOINT ["./entrypoint.sh"]

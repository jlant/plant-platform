# ADR-002: Docker Compose and Caddy on the Ubuntu VM

- Status: Accepted
- Date: 2026-11-30

## Context

IT provides one Ubuntu Server VM (`ky01engdev`). Users must reach apps from a browser with
nothing installed on their PCs.

## Decision

- Each app is a **Docker Compose** stack: PostgreSQL, the Django app under Gunicorn, and **Caddy**
  as the reverse proxy.
- Each stack listens on its own port (`HTTP_PORT` in `.env`) until a shared proxy is worth it.
- Configuration and secrets come from a `.env` file on the server that is never committed.
- Deploys are `git pull --ff-only` then `docker compose up -d --build`.

## Consequences

- Rebuilding the server means installing Docker, cloning the repo and restoring `.env` and a
  database backup.
- Several stacks on one VM will eventually justify one shared Caddy routing by hostname.

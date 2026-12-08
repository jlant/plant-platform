# Plant Platform

Internal tools for the plant, built to replace undocumented legacy programs with tested,
version-controlled and documented software. The first app is the **downtime reason-code master
list**: one maintained list of why machines stop, with full change history.

- Architecture decisions: [`docs/adr/`](docs/adr/)
- The reason codes, their rules and the legacy mapping: [`docs/reason-codes.md`](docs/reason-codes.md)

## Layout

```text
plant-platform/
├── apps/portal/            Django project (settings in config/, apps in portal/)
│   ├── data/               Seed CSVs for the reason-code master list
│   └── tests/              pytest tests for the portal
├── libs/plantcore/         Domain rules in plain Python, shared by every app
├── docs/                   ADRs and reference docs
├── docker-compose.yml      Server stack: PostgreSQL + portal + Caddy
├── compose.dev.yml         Local override: exposes PostgreSQL on 127.0.0.1
└── justfile                Every day-to-day command
```

## Local development

Prerequisites: [uv](https://docs.astral.sh/uv/), [just](https://just.systems/) and Docker.

### First run after cloning this scaffold (once only)

The scaffold ships without two generated files. Create and commit them before anything else:

```bash
just setup                                         # creates uv.lock
just db
just manage makemigrations accounts downtime       # creates the initial migrations
git add uv.lock apps/portal/portal/*/migrations/0001_initial.py
git commit -m "Add lockfile and initial migrations"
```

CI and the Docker build both require these files.

### Every day

```bash
cp .env.example .env          # the POSTGRES_* values are all local dev needs
just setup                    # install packages and dev tools
just db                       # start PostgreSQL in Docker
just manage migrate
just import-codes             # load the reason-code master list
just manage createsuperuser
just dev                      # http://127.0.0.1:8000/ and /admin/
```

`just` on its own lists every recipe. Before each commit: `just fmt`, `just lint`, `just test`.

Settings modules: `manage.py` defaults to `config.settings.dev`, Gunicorn's `wsgi.py` defaults to
`config.settings.prod`, and pytest uses `config.settings.test`.

## Deployment (ky01engdev)

First time:

```bash
git clone <repo-url> ~/apps/plant-platform && cd ~/apps/plant-platform
cp .env.example .env          # set a real secret key, DB password, hosts and port
docker compose up -d --build
docker compose exec web python manage.py import_reason_codes \
    --categories data/reason_categories.csv --codes data/reason_codes.csv
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py check --deploy
```

Updates:

```bash
git pull --ff-only
docker compose up -d --build
docker image prune -f
docker builder prune -f
```

The app runs over HTTP until IT issues a certificate ([ADR-003](docs/adr/0003-http-until-certificate.md)).
**Do not add Active Directory login before HTTPS is in place.**

## Backups

The database lives in the `pgdata` Docker volume. Take a dump before every deploy and nightly:

```bash
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB"' \
    > ~/backups/plant-$(date +%F).dump
```

Restore into an empty database with `pg_restore`. Test a restore before you need one.

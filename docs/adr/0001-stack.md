# ADR-001: Django, HTMX and PostgreSQL for internal web apps

- Status: Accepted
- Date: 2026-11-30

## Context

The plant's management and floor tools are legacy VB6/VB.NET/C# programs with no version control,
installed machine by machine. Replacements will be built and maintained mostly by one engineer,
must outlive that engineer, and are mainly forms, tables, admin screens and dashboards.

## Decision

- **Python 3.13** with **uv** for environments and lockfiles.
- **Django** for web apps: authentication, ORM, migrations, forms and the admin are built in.
- **Server-rendered templates + HTMX** for interactivity. No single-page-app framework until a
  screen genuinely needs heavy client-side state.
- **PostgreSQL** everywhere: local development, CI and the server, so behaviour never differs.
- Business rules live in **`libs/plantcore`** as plain Python, independent of Django.

## Consequences

- One language and one codebase per app; a successor needs Python and Django, both common skills.
- FastAPI (Flask, React) were considered and rejected for now: they would require assembling the
  pieces Django already provides. FastAPI remains an option for a future UI-less service.

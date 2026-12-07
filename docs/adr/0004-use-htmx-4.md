# ADR-004: Use latest vendored HTMX 4.0.1 

- Status: Accepted
- Date: 2026-12-07

## Context

Starting a new project with the latest HTMX release.

## Decision

- Using the latest htmx version avoids a version 2 to version 4 migration in the future.
- Using the latest htmx version allows for this project to start using the updates and
  enhancements that have been added.

## Consequences

- base.html sets hx-headers:inherited with the CSRF token;
  test_csrf_token_reaches_htmx_requests guards it.
- Views returning form errors should respond with status 422, and htmx will swap the
  partial into place.
- Most examples online are still htmx 2. htmx 4.0 ships under npm's next tag rather than
  latest, so most tutorials, Stack Overflow answers, and AI suggestions will default to
  htmx 2 syntax for a while. When something doesn't work, check the migration guide
  first at https://four.htmx.org/docs/#migrating-from-htmx-2x-to-4x.

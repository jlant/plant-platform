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

- The htmx attribute inheritance is now explicit, so parent attributes reach children
  only when marked with an :inherited suffix.
- Error responses are now swapped into the page. In htmx 4 only 204 and 304 responses
  skip the swap by default, so a server-rendered 422 now goes into the target element
  instead of being discarded.
- Most examples online are still htmx 2. htmx 4.0 ships under npm's next tag rather than
  latest, so most tutorials, Stack Overflow answers, and AI suggestions will default to
  htmx 2 syntax for a while. When something doesn't work, check the migration guide
  first at https://four.htmx.org/docs/#migrating-from-htmx-2x-to-4x.

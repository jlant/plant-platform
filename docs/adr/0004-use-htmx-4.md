# ADR-004: Use latest vendored HTMX 4.0.1 

- Status: Accepted (temporary)
- Date: 2026-12-07

## Context

HTMX 4 was released in August 2026 while HTMX 2 remains npm's default until early 2027.

## Decision

- Use latest version with its updates and enhancements.

## Consequences

- Attribute inheritance is now explicit, so parent attributes reach children only when
  marked with an :inherited suffix. That matters for your CSRF header, because without
  it an hx-headers attribute passing a CSRF token to child elements silently stops
  working without :inherited and the server begins rejecting requests with a 403 while
  nothing looks broken.
- Error responses are now swapped into the page. In htmx 4 only 204 and 304 responses
  skip the swap by default, so a server-rendered 422 now goes into the target element
  instead of being discarded.
- Most examples online are still htmx 2. htmx 4.0 ships under npm's next tag rather than
  latest, so most tutorials, Stack Overflow answers, and AI suggestions will default to
  htmx 2 syntax for a while. When something doesn't work, check the migration guide
  first.

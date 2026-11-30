# ADR-003: Serve over HTTP until IT issues a certificate

- Status: Accepted (temporary)
- Date: 2026-11-30

## Context

IT will issue a certificate for `ky01engdev` later and has approved plain HTTP on the internal
network for now. Over HTTP, passwords and session cookies travel unencrypted.

## Decision

- Run over HTTP with `DJANGO_HTTPS=False`; the related Django deploy warnings are silenced
  explicitly in `config/settings/prod.py`.
- Accounts are local Django accounts for a few administrators, with passwords used nowhere else.
- **Active Directory login must not be enabled before HTTPS**, because users would send their
  Windows domain passwords in plain text.

## Consequences

- When the certificate arrives: configure Caddy with it, set `DJANGO_HTTPS=True`, change
  `DJANGO_CSRF_TRUSTED_ORIGINS` to `https://` origins, and mark this ADR superseded.

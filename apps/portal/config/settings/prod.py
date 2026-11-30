"""Server settings. Everything sensitive comes from the environment; nothing has a default."""

from .base import *

DEBUG = False
SECRET_KEY = env_str("DJANGO_SECRET_KEY")
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")

# HTTPS: off until IT issues a certificate for the server (docs/adr/0003).
# Turn on only when Caddy serves HTTPS; these settings break plain-HTTP logins.
HTTPS = env_bool("DJANGO_HTTPS")

if HTTPS:
    # Also change DJANGO_CSRF_TRUSTED_ORIGINS in .env to https:// origins.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 3600  # start small; raise once HTTPS is proven stable
    # Leave SECURE_HSTS_INCLUDE_SUBDOMAINS off: it would force HTTPS on every
    # subdomain of the company domain, including servers we don't control.
    SILENCED_SYSTEM_CHECKS = ["security.W005"]
else:
    # Accepted risk on the internal network until a certificate is available.
    SILENCED_SYSTEM_CHECKS = [
        "security.W004",
        "security.W008",
        "security.W012",
        "security.W016",
    ]

MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
        "OPTIONS": {
            "host": env_str("DJANGO_EMAIL_HOST", "localhost"),
            "port": int(env_str("DJANGO_EMAIL_PORT", "25")),
        },
    },
}

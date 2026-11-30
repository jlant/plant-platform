"""Local development: debug on, console email, local PostgreSQL container."""

from .base import *

DEBUG = True
SECRET_KEY = "django-insecure-dev-only-key"
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

MAILERS = {
    "default": {"BACKEND": "django.core.mail.backends.console.EmailBackend"},
}

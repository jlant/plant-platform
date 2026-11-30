from django.db import connection
from django.http import HttpRequest, HttpResponse


def healthz(request: HttpRequest) -> HttpResponse:
    """Liveness check for monitoring: the app is up and can reach its database."""
    connection.ensure_connection()
    return HttpResponse("ok", content_type="text/plain")

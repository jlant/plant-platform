import pytest
from django.urls import reverse

from .factories import LegacyCodeAliasFactory, ReasonCodeFactory

pytestmark = pytest.mark.django_db


def test_list_shows_active_codes_but_not_their_legacy_codes(client):
    alias = LegacyCodeAliasFactory(legacy_code="JAM")
    response = client.get(reverse("downtime:reason-code-list"))

    assert response.status_code == 200
    assert alias.reason_code.code in response.content.decode()
    assert alias.legacy_code not in response.content.decode()


def test_list_hides_inactive_codes(client):
    inactive = ReasonCodeFactory(is_active=False)
    response = client.get(reverse("downtime:reason-code-list"))

    assert inactive.code not in response.content.decode()


def test_list_hides_inactive_categories(client):
    reason = ReasonCodeFactory(category__is_active=False)
    response = client.get(reverse("downtime:reason-code-list"))

    assert reason.category.name not in response.content.decode()


def test_page_loads_bootstrap_and_htmx(client, db):
    html = client.get(reverse("downtime:reason-code-list")).content.decode()
    assert "/static/vendor/bootstrap-" in html
    assert "/static/vendor/htmx-" in html


def test_csrf_token_reaches_htmx_requests(client, db):
    """htmx 4 drops the CSRF header for child elements unless it is marked :inherited."""
    response = client.get(reverse("downtime:reason-code-list"))
    assert "hx-headers:inherited" in response.content.decode()

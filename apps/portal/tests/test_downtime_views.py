import pytest
from django.urls import reverse

from .factories import LegacyCodeAliasFactory, ReasonCodeFactory

pytestmark = pytest.mark.django_db


def test_list_shows_active_codes_and_their_legacy_codes(client):
    alias = LegacyCodeAliasFactory(legacy_code="JAM")
    response = client.get(reverse("downtime:reason-code-list"))

    assert response.status_code == 200
    assert alias.reason_code.code in response.content.decode()
    assert "JAM" in response.content.decode()


def test_list_hides_inactive_codes(client):
    inactive = ReasonCodeFactory(is_active=False)
    response = client.get(reverse("downtime:reason-code-list"))

    assert inactive.code not in response.content.decode()


def test_list_hides_inactive_categories(client):
    reason = ReasonCodeFactory(category__is_active=False)
    response = client.get(reverse("downtime:reason-code-list"))

    assert reason.category.name not in response.content.decode()

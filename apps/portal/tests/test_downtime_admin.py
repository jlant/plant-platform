import pytest
from django.urls import reverse

from .factories import ReasonCodeFactory

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    "url_name",
    [
        "admin:downtime_reasoncategory_changelist",
        "admin:downtime_reasoncode_changelist",
        "admin:downtime_legacycodealias_changelist",
        "admin:downtime_reasoncode_add",
    ],
)
def test_admin_pages_load(admin_client, url_name):
    ReasonCodeFactory()
    assert admin_client.get(reverse(url_name)).status_code == 200


def test_reason_code_change_page_loads(admin_client):
    reason = ReasonCodeFactory()
    url = reverse("admin:downtime_reasoncode_change", args=[reason.pk])
    assert admin_client.get(url).status_code == 200


def test_reason_codes_cannot_be_deleted_from_admin(admin_client):
    reason = ReasonCodeFactory()
    url = reverse("admin:downtime_reasoncode_delete", args=[reason.pk])
    assert admin_client.get(url).status_code == 403


def test_deactivate_action(admin_client):
    reason = ReasonCodeFactory()
    admin_client.post(
        reverse("admin:downtime_reasoncode_changelist"),
        {"action": "deactivate", "_selected_action": [reason.pk]},
    )
    reason.refresh_from_db()
    assert reason.is_active is False
    assert reason.history.first().history_change_reason == "Deactivated from the admin list"

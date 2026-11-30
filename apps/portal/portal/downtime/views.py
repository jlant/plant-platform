from django.db.models import Prefetch
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from .models import ReasonCategory, ReasonCode


def reason_code_list(request: HttpRequest) -> HttpResponse:
    """The active master list, readable by anyone on the network."""
    active_codes = ReasonCode.objects.filter(is_active=True).prefetch_related("legacy_aliases")
    categories = ReasonCategory.objects.filter(is_active=True).prefetch_related(
        Prefetch("reason_codes", queryset=active_codes)
    )
    return render(request, "downtime/reason_code_list.html", {"categories": categories})

"""Downtime classification and reason-code format rules.

Downtime types follow OEE conventions:

- NOT_SCHEDULED time is outside planned production and is excluded from OEE entirely.
- PLANNED_STOP time (breaks, meetings, planned maintenance) is also excluded from availability.
- SETUP time (changeovers, roll changes) is planned but still counts as an availability loss,
  because shorter changeovers are a real improvement target.
- UNPLANNED time (breakdowns, waiting, quality holds) is an availability loss.
"""

import re
from enum import StrEnum

CATEGORY_CODE_PATTERN = r"^[A-Z]{3}$"
REASON_CODE_PATTERN = r"^[A-Z]{3}-[A-Z0-9]{2,10}$"

_REASON_CODE_RE = re.compile(REASON_CODE_PATTERN)


class DowntimeType(StrEnum):
    NOT_SCHEDULED = "not_scheduled"
    PLANNED_STOP = "planned_stop"
    SETUP = "setup"
    UNPLANNED = "unplanned"

    @property
    def label(self) -> str:
        return _LABELS[self]

    @property
    def is_planned(self) -> bool:
        """True when the stop was expected in advance."""
        return self is not DowntimeType.UNPLANNED

    @property
    def counts_against_availability(self) -> bool:
        """True when the lost time lowers OEE availability."""
        return self in (DowntimeType.SETUP, DowntimeType.UNPLANNED)


_LABELS = {
    DowntimeType.NOT_SCHEDULED: "Not scheduled",
    DowntimeType.PLANNED_STOP: "Planned stop",
    DowntimeType.SETUP: "Setup / changeover",
    DowntimeType.UNPLANNED: "Unplanned",
}


def is_valid_reason_code(code: str) -> bool:
    """True for codes like ``MEC-JAM``: a 3-letter category prefix, a hyphen, 2-10 characters."""
    return bool(_REASON_CODE_RE.fullmatch(code))


def code_matches_category(code: str, category_code: str) -> bool:
    """True when ``code`` carries its category's prefix, e.g. ``MEC-JAM`` in category ``MEC``."""
    return code.startswith(f"{category_code}-")

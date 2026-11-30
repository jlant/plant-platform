import pytest

from plantcore.downtime import (
    DowntimeType,
    code_matches_category,
    is_valid_reason_code,
)


@pytest.mark.parametrize(
    ("downtime_type", "planned", "availability_loss"),
    [
        (DowntimeType.NOT_SCHEDULED, True, False),
        (DowntimeType.PLANNED_STOP, True, False),
        (DowntimeType.SETUP, True, True),
        (DowntimeType.UNPLANNED, False, True),
    ],
)
def test_oee_treatment(downtime_type, planned, availability_loss):
    assert downtime_type.is_planned is planned
    assert downtime_type.counts_against_availability is availability_loss


def test_every_type_has_a_label():
    assert all(t.label for t in DowntimeType)


@pytest.mark.parametrize("code", ["MEC-JAM", "SET-CHANGE", "NSH-NOSCHED", "ELC-PLC1"])
def test_valid_codes(code):
    assert is_valid_reason_code(code)


@pytest.mark.parametrize(
    "code",
    ["mec-jam", "MECJAM", "ME-JAM", "MEC-J", "MEC-TOOLONGCODE1", "MEC-JAM ", "MEC_JAM"],
)
def test_invalid_codes(code):
    assert not is_valid_reason_code(code)


def test_code_matches_category():
    assert code_matches_category("MEC-JAM", "MEC")
    assert not code_matches_category("ELC-FAIL", "MEC")
    assert not code_matches_category("MECX-JAM", "MEC")

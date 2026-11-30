import csv
from io import StringIO

import pytest
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import CommandError

from portal.downtime.models import LegacyCodeAlias, ReasonCategory, ReasonCode

pytestmark = pytest.mark.django_db

DATA = settings.BASE_DIR / "data"
CATEGORIES = DATA / "reason_categories.csv"
CODES = DATA / "reason_codes.csv"


def run_import(*extra, categories=CATEGORIES, codes=CODES) -> str:
    out = StringIO()
    call_command(
        "import_reason_codes", "--categories", categories, "--codes", codes, *extra, stdout=out
    )
    return out.getvalue()


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def test_shipped_master_list_imports_cleanly():
    run_import()

    assert ReasonCategory.objects.count() == len(csv_rows(CATEGORIES))
    assert ReasonCode.objects.count() == len(csv_rows(CODES))
    alias = LegacyCodeAlias.objects.get(source="Legacy downtime DB", legacy_code="CHG")
    assert alias.reason_code.code == "SET-CHANGE"


def test_import_is_idempotent():
    run_import()
    run_import()

    assert ReasonCode.objects.count() == len(csv_rows(CODES))
    assert ReasonCode.objects.get(code="MEC-JAM").history.count() == 1


def test_import_does_not_overwrite_admin_edits_by_default():
    run_import()
    ReasonCode.objects.filter(code="MEC-JAM").update(name="Edited in admin")

    output = run_import()

    assert ReasonCode.objects.get(code="MEC-JAM").name == "Edited in admin"
    assert "kept (use --update)" in output


def test_update_flag_makes_entries_match_csv():
    run_import()
    ReasonCode.objects.filter(code="MEC-JAM").update(name="Edited in admin")

    run_import("--update")

    reason = ReasonCode.objects.get(code="MEC-JAM")
    assert reason.name == "Jam / minor stoppage"
    assert reason.history.first().history_change_reason == "Imported from reason_codes.csv"


def test_dry_run_saves_nothing():
    output = run_import("--dry-run")

    assert ReasonCode.objects.count() == 0
    assert "Dry run" in output


def test_invalid_row_rolls_back_everything(tmp_path):
    bad_codes = tmp_path / "codes.csv"
    bad_codes.write_text(
        "code,category,name,description,requires_note,sort_order,legacy_source,legacy_codes\n"
        "MEC-JAM,MEC,Jam,,false,10,,\n"
        "ELC-JAM,MEC,Wrong prefix,,false,20,,\n"
    )

    with pytest.raises(CommandError, match="must start with MEC-"):
        run_import(codes=bad_codes)

    assert ReasonCategory.objects.count() == 0
    assert ReasonCode.objects.count() == 0


def test_missing_column_is_reported(tmp_path):
    bad_codes = tmp_path / "codes.csv"
    bad_codes.write_text("code,name\nMEC-JAM,Jam\n")

    with pytest.raises(CommandError, match="missing columns"):
        run_import(codes=bad_codes)

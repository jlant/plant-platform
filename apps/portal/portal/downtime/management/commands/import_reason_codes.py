"""Load the reason-code master list from CSV.

After the first load, the admin is the source of truth: by default this command only creates
entries that don't exist yet and never touches existing ones. Pass --update to make existing
entries match the CSV. Nothing is ever deleted.
"""

import csv
from collections import Counter
from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import models, transaction

from portal.downtime.models import LegacyCodeAlias, ReasonCategory, ReasonCode

CATEGORY_COLUMNS = {"code", "name", "downtime_type", "sort_order", "description"}
CODE_COLUMNS = {
    "code",
    "category",
    "name",
    "description",
    "requires_note",
    "sort_order",
    "legacy_source",
    "legacy_codes",
}
TRUE_VALUES = {"1", "true", "yes", "y"}


class DryRunRollback(Exception):
    """Raised inside the transaction to undo a dry run."""


def read_csv(path: Path, required: set[str]) -> list[dict[str, str]]:
    if not path.is_file():
        raise CommandError(f"File not found: {path}")
    # utf-8-sig accepts files saved by Excel, which start with a byte-order mark.
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise CommandError(f"{path.name} is missing columns: {', '.join(sorted(missing))}")
        return [{k: (v or "").strip() for k, v in row.items()} for row in reader]


class Command(BaseCommand):
    help = "Create (and with --update, update) reason categories and codes from CSV files."

    def add_arguments(self, parser):
        parser.add_argument("--categories", type=Path, required=True)
        parser.add_argument("--codes", type=Path, required=True)
        parser.add_argument(
            "--update", action="store_true", help="Make existing entries match the CSV."
        )
        parser.add_argument(
            "--dry-run", action="store_true", help="Validate and report without saving."
        )

    def handle(self, *args, **options):
        self.counts: Counter[str] = Counter()
        self.update = options["update"]
        self.reason = f"Imported from {options['codes'].name}"
        category_rows = read_csv(options["categories"], CATEGORY_COLUMNS)
        code_rows = read_csv(options["codes"], CODE_COLUMNS)

        try:
            with transaction.atomic():
                self.import_categories(category_rows)
                self.import_codes(code_rows)
                if options["dry_run"]:
                    raise DryRunRollback
        except DryRunRollback:
            self.stdout.write(self.style.WARNING("Dry run: nothing was saved."))

        for key, count in sorted(self.counts.items()):
            self.stdout.write(f"{key}: {count}")
        self.stdout.write(self.style.SUCCESS("Done."))

    def import_categories(self, rows: list[dict[str, str]]) -> None:
        for row in rows:
            self.upsert(
                ReasonCategory,
                lookup={"code": row["code"]},
                values={
                    "name": row["name"],
                    "downtime_type": row["downtime_type"],
                    "sort_order": int(row["sort_order"] or 0),
                    "description": row["description"],
                },
            )

    def import_codes(self, rows: list[dict[str, str]]) -> None:
        for row in rows:
            category = ReasonCategory.objects.filter(code=row["category"]).first()
            if category is None:
                raise CommandError(f"{row['code']}: unknown category {row['category']!r}")

            existing = ReasonCode.objects.filter(code=row["code"]).first()
            if existing and existing.category_id != category.pk:
                raise CommandError(
                    f"{row['code']} already exists in category {existing.category.code}; "
                    "a code cannot move category."
                )

            reason_code = self.upsert(
                ReasonCode,
                lookup={"code": row["code"]},
                values={
                    "category": category,
                    "name": row["name"],
                    "description": row["description"],
                    "requires_note": row["requires_note"].lower() in TRUE_VALUES,
                    "sort_order": int(row["sort_order"] or 0),
                },
            )

            legacy_codes = [c.strip() for c in row["legacy_codes"].split(";") if c.strip()]
            if legacy_codes and not row["legacy_source"]:
                raise CommandError(f"{row['code']}: legacy_codes given without legacy_source")
            for legacy_code in legacy_codes:
                self.upsert(
                    LegacyCodeAlias,
                    lookup={"source": row["legacy_source"], "legacy_code": legacy_code},
                    values={"reason_code": reason_code},
                )

    def upsert(self, model: type[models.Model], lookup: dict, values: dict) -> models.Model:
        name = model._meta.verbose_name
        obj = model.objects.filter(**lookup).first()

        if obj is None:
            obj = model(**lookup, **values)
            action = "created"
        else:
            changed = {field: v for field, v in values.items() if getattr(obj, field) != v}
            if not changed:
                self.counts[f"{name} unchanged"] += 1
                return obj
            if not self.update:
                self.counts[f"{name} differs from CSV, kept (use --update)"] += 1
                return obj
            for field, value in changed.items():
                setattr(obj, field, value)
            action = "updated"

        obj._change_reason = self.reason
        try:
            obj.full_clean()
        except ValidationError as error:
            label = " ".join(str(v) for v in lookup.values())
            raise CommandError(f"{name} {label}: {'; '.join(error.messages)}") from error
        obj.save()
        self.counts[f"{name} {action}"] += 1
        return obj

"""The plant's master list of downtime reasons.

Rules that keep years of downtime history meaningful:

1. Categories and codes are never deleted, only deactivated.
2. A code's identifier and category are fixed once created; its name and description can change.
3. Every change is recorded with who made it and when (django-simple-history).
"""

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from simple_history.models import HistoricalRecords

from plantcore.downtime import (
    CATEGORY_CODE_PATTERN,
    REASON_CODE_PATTERN,
    DowntimeType,
    code_matches_category,
)

DOWNTIME_TYPE_CHOICES = [(t.value, t.label) for t in DowntimeType]


class ReasonCategory(models.Model):
    code = models.CharField(
        max_length=3,
        unique=True,
        validators=[RegexValidator(CATEGORY_CODE_PATTERN, "Use exactly three uppercase letters.")],
        help_text="Three uppercase letters that prefix every code in the category, e.g. MEC.",
    )
    name = models.CharField(max_length=60, unique=True)
    description = models.TextField(blank=True)
    downtime_type = models.CharField(
        max_length=20,
        choices=DOWNTIME_TYPE_CHOICES,
        help_text="How time lost to this category counts in OEE.",
    )
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(
        default=True,
        help_text="Inactive categories are hidden from new choices but kept for history.",
    )
    history = HistoricalRecords()

    class Meta:
        ordering = ["sort_order", "code"]
        verbose_name_plural = "reason categories"

    def __str__(self) -> str:
        return f"{self.code} · {self.name}"

    def clean(self) -> None:
        super().clean()
        if self.pk:
            original = ReasonCategory.objects.filter(pk=self.pk).values_list("code", flat=True)
            if original and original[0] != self.code:
                raise ValidationError(
                    {"code": "A category's code cannot change once created; add a new one."}
                )

    @property
    def type(self) -> DowntimeType:
        return DowntimeType(self.downtime_type)


class ReasonCode(models.Model):
    code = models.CharField(
        max_length=14,
        unique=True,
        validators=[
            RegexValidator(
                REASON_CODE_PATTERN,
                "Use the category prefix, a hyphen, then 2-10 uppercase letters or digits, "
                "e.g. MEC-JAM.",
            )
        ],
        help_text="Permanent identifier, e.g. MEC-JAM. Cannot change once created.",
    )
    name = models.CharField(max_length=80, help_text="Short label shown to operators.")
    description = models.TextField(blank=True, help_text="When to use this code.")
    category = models.ForeignKey(
        ReasonCategory,
        on_delete=models.PROTECT,
        related_name="reason_codes",
        limit_choices_to={"is_active": True},
    )
    requires_note = models.BooleanField(
        default=False,
        help_text="Operators must add a note when choosing this code (e.g. Other).",
    )
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(
        default=True,
        help_text="Inactive codes are hidden from new choices but kept for history.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    history = HistoricalRecords()

    class Meta:
        ordering = ["category__sort_order", "sort_order", "code"]

    def __str__(self) -> str:
        return f"{self.code} · {self.name}"

    def clean(self) -> None:
        super().clean()
        if self.pk:
            original = ReasonCode.objects.filter(pk=self.pk).values("code", "category_id").first()
            if original and original["code"] != self.code:
                raise ValidationError(
                    {"code": "A code cannot change once created. Deactivate it and add a new one."}
                )
            if original and original["category_id"] != self.category_id:
                raise ValidationError(
                    {"category": "A code cannot move category. Deactivate it and add a new one."}
                )
        if self.code and self.category_id:
            prefix = (
                ReasonCategory.objects.filter(pk=self.category_id)
                .values_list("code", flat=True)
                .first()
            )
            if prefix and not code_matches_category(self.code, prefix):
                raise ValidationError(
                    {"code": f"Codes in this category must start with {prefix}-."}
                )

    @property
    def type(self) -> DowntimeType:
        return self.category.type


class LegacyCodeAlias(models.Model):
    """Maps a code used by a legacy system to its replacement, so old data can be translated."""

    source = models.CharField(
        max_length=60,
        help_text='Where the legacy code is used, e.g. "Legacy downtime DB".',
    )
    legacy_code = models.CharField(max_length=30)
    reason_code = models.ForeignKey(
        ReasonCode, on_delete=models.PROTECT, related_name="legacy_aliases"
    )
    notes = models.TextField(blank=True)
    history = HistoricalRecords()

    class Meta:
        ordering = ["source", "legacy_code"]
        verbose_name = "legacy code alias"
        verbose_name_plural = "legacy code aliases"
        constraints = [
            models.UniqueConstraint(
                fields=["source", "legacy_code"], name="unique_legacy_code_per_source"
            )
        ]

    def __str__(self) -> str:
        return f"{self.source}: {self.legacy_code}"

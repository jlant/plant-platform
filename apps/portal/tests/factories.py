import factory

from plantcore.downtime import DowntimeType
from portal.downtime.models import LegacyCodeAlias, ReasonCategory, ReasonCode


def _three_letters(n: int) -> str:
    """0 -> AAA, 1 -> AAB, ... so every factory category gets a unique valid code."""
    return "".join(chr(65 + (n // 26**i) % 26) for i in (2, 1, 0))


class ReasonCategoryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ReasonCategory

    code = factory.Sequence(_three_letters)
    name = factory.Sequence(lambda n: f"Category {n}")
    downtime_type = DowntimeType.UNPLANNED.value


class ReasonCodeFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ReasonCode

    category = factory.SubFactory(ReasonCategoryFactory)
    code = factory.LazyAttributeSequence(lambda o, n: f"{o.category.code}-C{n:02d}")
    name = factory.Sequence(lambda n: f"Reason {n}")


class LegacyCodeAliasFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = LegacyCodeAlias

    source = "Legacy downtime DB"
    legacy_code = factory.Sequence(lambda n: f"OLD{n}")
    reason_code = factory.SubFactory(ReasonCodeFactory)

import pytest
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError

from plantcore.downtime import DowntimeType

from .factories import ReasonCategoryFactory, ReasonCodeFactory

pytestmark = pytest.mark.django_db


def test_valid_code_passes_validation():
    reason = ReasonCodeFactory.build(category=ReasonCategoryFactory(code="MEC"), code="MEC-JAM")
    reason.full_clean()


def test_code_must_carry_its_category_prefix():
    reason = ReasonCodeFactory.build(category=ReasonCategoryFactory(code="MEC"), code="ELC-JAM")
    with pytest.raises(ValidationError) as excinfo:
        reason.full_clean()
    assert "code" in excinfo.value.message_dict


@pytest.mark.parametrize("bad_code", ["mec-jam", "MEC_JAM", "MEC-J"])
def test_code_format_is_enforced(bad_code):
    reason = ReasonCodeFactory.build(category=ReasonCategoryFactory(code="MEC"), code=bad_code)
    with pytest.raises(ValidationError):
        reason.full_clean()


def test_code_cannot_change_after_creation():
    reason = ReasonCodeFactory(category=ReasonCategoryFactory(code="MEC"), code="MEC-JAM")
    reason.code = "MEC-JAM2"
    with pytest.raises(ValidationError) as excinfo:
        reason.full_clean()
    assert "code" in excinfo.value.message_dict


def test_code_cannot_move_category():
    reason = ReasonCodeFactory(category=ReasonCategoryFactory(code="MEC"), code="MEC-JAM")
    reason.category = ReasonCategoryFactory(code="ELC")
    with pytest.raises(ValidationError) as excinfo:
        reason.full_clean()
    assert "category" in excinfo.value.message_dict


def test_category_code_cannot_change_after_creation():
    category = ReasonCategoryFactory(code="MEC")
    category.code = "MCH"
    with pytest.raises(ValidationError):
        category.full_clean()


def test_name_and_description_can_change():
    reason = ReasonCodeFactory(category=ReasonCategoryFactory(code="MEC"), code="MEC-JAM")
    reason.name = "Jam or minor stoppage"
    reason.description = "Short stop cleared by the operator."
    reason.full_clean()


def test_category_with_codes_cannot_be_deleted():
    reason = ReasonCodeFactory()
    with pytest.raises(ProtectedError):
        reason.category.delete()


def test_changes_are_recorded_in_history():
    reason = ReasonCodeFactory()
    reason.name = "Renamed"
    reason.save()

    assert reason.history.count() == 2
    assert reason.history.first().name == "Renamed"


def test_code_type_comes_from_its_category():
    category = ReasonCategoryFactory(downtime_type=DowntimeType.SETUP.value)
    reason = ReasonCodeFactory(category=category)

    assert reason.type is DowntimeType.SETUP
    assert reason.type.counts_against_availability

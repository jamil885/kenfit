from types import SimpleNamespace

import pytest

from app.engine.workout_generator import resolve_split_type
from app.services.recommendations import _normalized_equipment


@pytest.mark.parametrize(
    ("selected", "expected"),
    [
        (["dumbbells"], "dumbbell"),
        (["bands"], "resistance_band"),
        (["resistance bands"], "resistance_band"),
        (["mancuernas"], "dumbbell"),
        (["bandas elasticas"], "resistance_band"),
    ],
)
def test_equipment_aliases_normalize_to_catalogue_values(selected, expected):
    assert expected in _normalized_equipment(selected)


@pytest.mark.parametrize("days", [1, 2, 3, 4])
def test_beginner_can_choose_supported_strength_frequency(days):
    request = SimpleNamespace(
        discipline="strength",
        days_per_week=days,
        split_type="auto",
    )
    assert resolve_split_type(request, "beginner", "general_fitness")


def test_beginner_five_day_upper_lower_is_rejected_consistently():
    request = SimpleNamespace(
        discipline="strength",
        days_per_week=5,
        split_type="upper_lower",
    )
    with pytest.raises(ValueError, match="no more than four"):
        resolve_split_type(request, "beginner", "general_fitness")


def test_intermediate_five_day_upper_lower_remains_available():
    request = SimpleNamespace(
        discipline="strength",
        days_per_week=5,
        split_type="upper_lower",
    )
    assert (
        resolve_split_type(request, "intermediate", "general_fitness")
        == "upper_lower"
    )

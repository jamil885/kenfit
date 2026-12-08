from datetime import date

import pytest

from app.engine.cycle_estimation import estimate_cycle


def test_estimates_menstrual_phase_and_next_period():
    result = estimate_cycle(
        last_period_start=date(2026, 1, 1),
        cycle_length_days=28,
        period_length_days=5,
        as_of=date(2026, 1, 3),
    )
    assert result.cycle_day == 3
    assert result.estimated_phase == "menstrual_estimated"
    assert result.next_period_start == date(2026, 1, 29)
    assert result.is_estimate is True


def test_estimates_follicular_phase():
    result = estimate_cycle(
        last_period_start=date(2026, 1, 1),
        cycle_length_days=28,
        period_length_days=5,
        as_of=date(2026, 1, 8),
    )
    assert result.cycle_day == 8
    assert result.estimated_phase == "follicular_estimated"


def test_estimates_ovulatory_window():
    result = estimate_cycle(
        last_period_start=date(2026, 1, 1),
        cycle_length_days=28,
        period_length_days=5,
        as_of=date(2026, 1, 14),
    )
    assert result.cycle_day == 14
    assert result.estimated_phase == "ovulatory_window_estimated"


def test_estimates_luteal_phase():
    result = estimate_cycle(
        last_period_start=date(2026, 1, 1),
        cycle_length_days=28,
        period_length_days=5,
        as_of=date(2026, 1, 20),
    )
    assert result.cycle_day == 20
    assert result.estimated_phase == "luteal_estimated"


@pytest.mark.parametrize(
    ("cycle_length", "period_length"),
    [(20, 5), (46, 5), (28, 1), (28, 11), (28, 28)],
)
def test_rejects_invalid_cycle_parameters(cycle_length, period_length):
    with pytest.raises(ValueError):
        estimate_cycle(
            last_period_start=date(2026, 1, 1),
            cycle_length_days=cycle_length,
            period_length_days=period_length,
            as_of=date(2026, 1, 3),
        )


def test_rejects_future_period_start():
    with pytest.raises(ValueError):
        estimate_cycle(
            last_period_start=date(2026, 1, 10),
            cycle_length_days=28,
            period_length_days=5,
            as_of=date(2026, 1, 9),
        )


def test_handles_cycle_rollover():
    result = estimate_cycle(
        last_period_start=date(2025, 12, 20),
        cycle_length_days=28,
        period_length_days=5,
        as_of=date(2026, 1, 18),
    )
    assert result.cycle_day == 2
    assert result.estimated_phase == "menstrual_estimated"
    assert result.next_period_start == date(2026, 2, 15)

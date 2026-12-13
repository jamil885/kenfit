"""Deterministic, non-clinical menstrual-cycle calendar estimates."""

from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class CycleEstimate:
    cycle_day: int
    estimated_phase: str
    next_period_start: date
    is_estimate: bool = True
    notice: str = (
        "Estimación orientativa basada en las fechas y duración que registraste. "
        "No confirma ovulación ni cambios hormonales."
    )


def estimate_cycle(
    *,
    last_period_start: date,
    cycle_length_days: int,
    period_length_days: int,
    as_of: date | None = None,
) -> CycleEstimate:
    """Estimate calendar phase from self-reported dates; never infer medical status.

    Phase boundaries are approximate calendar conventions only. They must not
    be used alone to prescribe or automatically modify exercise or nutrition.
    """
    today = as_of or date.today()
    if last_period_start > today:
        raise ValueError("Last period start cannot be in the future")
    if not 21 <= cycle_length_days <= 45:
        raise ValueError("Cycle length must be between 21 and 45 days")
    if not 2 <= period_length_days <= 10:
        raise ValueError("Period length must be between 2 and 10 days")
    if period_length_days >= cycle_length_days:
        raise ValueError("Period length must be shorter than cycle length")

    elapsed_days = (today - last_period_start).days
    cycle_number, day_offset = divmod(elapsed_days, cycle_length_days)
    cycle_day = day_offset + 1
    next_period_start = last_period_start + timedelta(
        days=(cycle_number + 1) * cycle_length_days
    )

    # Calendar estimate only: ovulation is conventionally approximated as
    # occurring about 14 days before the next expected period.
    estimated_ovulation_day = cycle_length_days - 14
    if cycle_day <= period_length_days:
        phase = "menstrual_estimated"
    elif estimated_ovulation_day - 1 <= cycle_day <= estimated_ovulation_day + 1:
        phase = "ovulatory_window_estimated"
    elif cycle_day < estimated_ovulation_day - 1:
        phase = "follicular_estimated"
    else:
        phase = "luteal_estimated"

    return CycleEstimate(
        cycle_day=cycle_day,
        estimated_phase=phase,
        next_period_start=next_period_start,
    )

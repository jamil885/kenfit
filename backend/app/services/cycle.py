from datetime import date

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.engine.cycle_estimation import estimate_cycle
from app.models.cycle import CycleDailyLog, CyclePeriod, CycleSettings


def get_settings(db: Session, user_id: int):
    return db.get(CycleSettings, user_id)


def save_settings(db: Session, user_id: int, data: dict):
    settings = get_settings(db, user_id)
    if settings is None:
        settings = CycleSettings(user_id=user_id, **data)
        db.add(settings)
    else:
        for key, value in data.items():
            setattr(settings, key, value)
    db.commit()
    db.refresh(settings)
    return settings


def list_periods(db: Session, user_id: int):
    return list(
        db.scalars(
            select(CyclePeriod)
            .where(CyclePeriod.user_id == user_id)
            .order_by(CyclePeriod.start_date.desc())
        )
    )


def _validate_period_overlap(db: Session, user_id: int, start_date: date, end_date: date | None, exclude_id: int | None = None):
    periods = db.scalars(select(CyclePeriod).where(CyclePeriod.user_id == user_id))
    new_end = end_date or start_date
    for period in periods:
        if period.id == exclude_id:
            continue
        old_end = period.end_date or period.start_date
        if start_date <= old_end and period.start_date <= new_end:
            raise ValueError("Period dates overlap an existing record")


def create_period(db: Session, user_id: int, data: dict):
    _validate_period_overlap(db, user_id, data["start_date"], data.get("end_date"))
    period = CyclePeriod(user_id=user_id, **data)
    db.add(period)
    db.commit()
    db.refresh(period)
    return period


def update_period(db: Session, user_id: int, period_id: int, data: dict):
    period = db.scalar(
        select(CyclePeriod).where(
            CyclePeriod.id == period_id, CyclePeriod.user_id == user_id
        )
    )
    if period is None:
        return None
    start_date = data.get("start_date", period.start_date)
    end_date = data.get("end_date", period.end_date)
    if end_date is not None and end_date < start_date:
        raise ValueError("Period end date cannot be before start date")
    _validate_period_overlap(db, user_id, start_date, end_date, period.id)
    period.start_date = start_date
    period.end_date = end_date
    db.commit()
    db.refresh(period)
    return period


def delete_period(db: Session, user_id: int, period_id: int):
    period = db.scalar(
        select(CyclePeriod).where(
            CyclePeriod.id == period_id, CyclePeriod.user_id == user_id
        )
    )
    if period is None:
        return False
    db.delete(period)
    db.commit()
    return True


def list_daily_logs(db: Session, user_id: int):
    return list(
        db.scalars(
            select(CycleDailyLog)
            .where(CycleDailyLog.user_id == user_id)
            .order_by(CycleDailyLog.recorded_on.desc())
        )
    )


def create_daily_log(db: Session, user_id: int, data: dict):
    log = CycleDailyLog(user_id=user_id, **data)
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def update_daily_log(db: Session, user_id: int, log_id: int, data: dict):
    log = db.scalar(
        select(CycleDailyLog).where(
            CycleDailyLog.id == log_id, CycleDailyLog.user_id == user_id
        )
    )
    if log is None:
        return None
    for key, value in data.items():
        setattr(log, key, value)
    db.commit()
    db.refresh(log)
    return log


def delete_daily_log(db: Session, user_id: int, log_id: int):
    log = db.scalar(
        select(CycleDailyLog).where(
            CycleDailyLog.id == log_id, CycleDailyLog.user_id == user_id
        )
    )
    if log is None:
        return False
    db.delete(log)
    db.commit()
    return True


def delete_cycle_data(db: Session, user_id: int):
    db.execute(delete(CycleDailyLog).where(CycleDailyLog.user_id == user_id))
    db.execute(delete(CyclePeriod).where(CyclePeriod.user_id == user_id))
    db.execute(delete(CycleSettings).where(CycleSettings.user_id == user_id))
    db.commit()


def get_overview(db: Session, user_id: int, as_of: date | None = None):
    settings = get_settings(db, user_id)
    if settings is None or not settings.enabled:
        return {"enabled": False, "notice": "KenFit Cycle está desactivado."}
    latest_period = db.scalar(
        select(CyclePeriod)
        .where(CyclePeriod.user_id == user_id)
        .order_by(CyclePeriod.start_date.desc())
        .limit(1)
    )
    if latest_period is None:
        return {
            "enabled": True,
            "notice": "Registra el inicio de tu último periodo para mostrar una estimación.",
        }
    estimate = estimate_cycle(
        last_period_start=latest_period.start_date,
        cycle_length_days=settings.average_cycle_length,
        period_length_days=settings.average_period_length,
        as_of=as_of,
    )
    return {
        "enabled": True,
        "cycle_day": estimate.cycle_day,
        "estimated_phase": estimate.estimated_phase,
        "next_period_start": estimate.next_period_start,
        "notice": estimate.notice,
    }


def get_recommendations(db: Session, user_id: int):
    from app.engine.cycle_adaptation import recommend_cycle_adaptation

    settings = get_settings(db, user_id)
    if settings is None or not settings.enabled:
        return {
            "enabled": False,
            "training_adjustment": None,
            "training_message": "Activa KenFit Cycle si deseas recibir recomendaciones.",
            "nutrition_guidance": [],
            "based_on": [],
            "notice": "KenFit Cycle está desactivado. No se modifica tu plan.",
        }

    overview = get_overview(db, user_id)
    latest_log = db.scalar(
        select(CycleDailyLog)
        .where(
            CycleDailyLog.user_id == user_id,
            CycleDailyLog.recorded_on == date.today(),
        )
        .limit(1)
    )
    suggestion = recommend_cycle_adaptation(
        energy_level=latest_log.energy_level if latest_log else None,
        pain_level=latest_log.pain_level if latest_log else None,
        symptoms=latest_log.symptoms if latest_log else [],
    )
    return {
        "enabled": True,
        "estimated_phase": overview.get("estimated_phase"),
        "last_reported_on": latest_log.recorded_on if latest_log else None,
        **suggestion,
        "nutrition_guidance": [
            "Mantén una alimentación suficiente y regular acorde con tu objetivo.",
            "Hidrátate y elige alimentos que toleres bien; no se cambian calorías ni macros por una fase estimada.",
        ],
        "notice": (
            "La fase es una estimación de calendario, no una medición hormonal. "
            "Estas sugerencias se basan en tu bienestar reportado y no modifican "
            "automáticamente tu plan ni sustituyen orientación profesional."
        ),
    }

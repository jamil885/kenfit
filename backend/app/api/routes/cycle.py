from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.cycle import (
    CycleDailyLogInput,
    CycleDailyLogResponse,
    CycleOverviewResponse,\n    CycleRecommendationsResponse,
    CyclePeriodInput,
    CyclePeriodResponse,
    CycleSettingsInput,
    CycleSettingsResponse,
)
from app.services import cycle as service

router = APIRouter(prefix="/cycle", tags=["KenFit Cycle"])


@router.get("/settings", response_model=CycleSettingsResponse | None)
def read_settings(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return service.get_settings(db, current_user.id)


@router.put("/settings", response_model=CycleSettingsResponse)
def write_settings(
    data: CycleSettingsInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.save_settings(db, current_user.id, data.model_dump())


@router.get("/overview", response_model=CycleOverviewResponse)
def read_overview(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return service.get_overview(db, current_user.id)



@router.get("/recommendations", response_model=CycleRecommendationsResponse)
def read_recommendations(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return service.get_recommendations(db, current_user.id)


@router.get("/periods", response_model=list[CyclePeriodResponse])
def read_periods(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return service.list_periods(db, current_user.id)


@router.post(
    "/periods",
    response_model=CyclePeriodResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_period(
    data: CyclePeriodInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return service.create_period(db, current_user.id, data.model_dump())
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "A period with that start date already exists") from error


@router.patch("/periods/{period_id}", response_model=CyclePeriodResponse)
def edit_period(
    period_id: int,
    data: CyclePeriodInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        period = service.update_period(db, current_user.id, period_id, data.model_dump())
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    if period is None:
        raise HTTPException(404, "Period not found")
    return period


@router.delete("/periods/{period_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_period(
    period_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not service.delete_period(db, current_user.id, period_id):
        raise HTTPException(404, "Period not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/daily-logs", response_model=list[CycleDailyLogResponse])
def read_daily_logs(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return service.list_daily_logs(db, current_user.id)


@router.post(
    "/daily-logs",
    response_model=CycleDailyLogResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_daily_log(
    data: CycleDailyLogInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return service.create_daily_log(db, current_user.id, data.model_dump())
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "A daily log for that date already exists") from error


@router.patch("/daily-logs/{log_id}", response_model=CycleDailyLogResponse)
def edit_daily_log(
    log_id: int,
    data: CycleDailyLogInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        log = service.update_daily_log(
            db, current_user.id, log_id, data.model_dump()
        )
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "A daily log for that date already exists") from error
    if log is None:
        raise HTTPException(404, "Daily log not found")
    return log


@router.delete("/daily-logs/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_daily_log(
    log_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not service.delete_daily_log(db, current_user.id, log_id):
        raise HTTPException(404, "Daily log not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/data", status_code=status.HTTP_204_NO_CONTENT)
def erase_cycle_data(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    service.delete_cycle_data(db, current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

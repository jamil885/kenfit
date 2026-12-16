from datetime import date, datetime

from pydantic import Field, field_validator, model_validator

from app.schemas.common import Schema


class CycleSettingsInput(Schema):
    enabled: bool
    average_cycle_length: int = Field(default=28, ge=21, le=45)
    average_period_length: int = Field(default=5, ge=2, le=10)

    @model_validator(mode="after")
    def validate_period_length(self):
        if self.average_period_length >= self.average_cycle_length:
            raise ValueError("Period length must be shorter than cycle length")
        return self


class CycleSettingsResponse(CycleSettingsInput):
    user_id: int
    created_at: datetime
    updated_at: datetime


class CyclePeriodInput(Schema):
    start_date: date
    end_date: date | None = None

    @field_validator("start_date", "end_date")
    @classmethod
    def not_future(cls, value):
        if value is not None and value > date.today():
            raise ValueError("Period dates cannot be in the future")
        return value

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date is not None:
            if self.end_date < self.start_date:
                raise ValueError("Period end date cannot be before start date")
            if (self.end_date - self.start_date).days > 9:
                raise ValueError("Period duration cannot exceed 10 days")
        return self


class CyclePeriodResponse(CyclePeriodInput):
    id: int
    user_id: int


class CycleDailyLogInput(Schema):
    recorded_on: date
    symptoms: list[str] = Field(default_factory=list, max_length=20)
    energy_level: int | None = Field(default=None, ge=1, le=5)
    pain_level: int | None = Field(default=None, ge=0, le=5)
    training_readiness: int | None = Field(default=None, ge=1, le=5)
    sleep_quality: int | None = Field(default=None, ge=1, le=5)
    stress_level: int | None = Field(default=None, ge=1, le=5)
    recovery_level: int | None = Field(default=None, ge=1, le=5)
    symptom_impact: int | None = Field(default=None, ge=0, le=5)

    @field_validator("recorded_on")
    @classmethod
    def not_future(cls, value):
        if value > date.today():
            raise ValueError("Log date cannot be in the future")
        return value

    @field_validator("symptoms")
    @classmethod
    def valid_symptoms(cls, values):
        allowed = {
            "cramps", "headache", "bloating", "fatigue", "breast_tenderness",
            "back_pain", "mood_changes", "acne", "nausea", "sleep_changes",
        }
        if len(set(values)) != len(values) or any(item not in allowed for item in values):
            raise ValueError("Symptoms contain unsupported or duplicate values")
        return values


class CycleDailyLogResponse(CycleDailyLogInput):
    id: int
    user_id: int


class CycleOverviewResponse(Schema):
    enabled: bool
    cycle_day: int | None = None
    estimated_phase: str | None = None
    next_period_start: date | None = None
    notice: str


class CycleRecommendationsResponse(Schema):
    enabled: bool
    estimated_phase: str | None = None
    last_reported_on: date | None = None
    training_adjustment: str | None = None
    training_message: str
    nutrition_guidance: list[str] = Field(default_factory=list)
    performance_guidance: list[str] = Field(default_factory=list)
    health_guidance: list[str] = Field(default_factory=list)
    based_on: list[str] = Field(default_factory=list)
    notice: str

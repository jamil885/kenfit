from datetime import date, datetime
from typing import Literal

from pydantic import Field, field_validator, model_validator

from app.schemas.common import Schema, not_future


class Macros(Schema):
    calories: float = Field(ge=0, le=10000)
    protein_g: float = Field(ge=0, le=1000)
    carbs_g: float = Field(ge=0, le=2000)
    fat_g: float = Field(ge=0, le=1000)



class FoodMacros(Schema):
    calories: float | None = Field(default=None, ge=0, le=10000)
    protein_g: float | None = Field(default=None, ge=0, le=1000)
    carbs_g: float | None = Field(default=None, ge=0, le=2000)
    fat_g: float | None = Field(default=None, ge=0, le=1000)


class NutrientTotals(Macros):
    fiber_g: float | None
    sugars_g: float | None
    saturated_fat_g: float | None
    sodium_mg: float | None
    cholesterol_mg: float | None
    potassium_mg: float | None
    calcium_mg: float | None
    iron_mg: float | None


class FoodCreate(FoodMacros):
    name: str = Field(min_length=2, max_length=250)
    name_es: str | None = Field(default=None, max_length=250)
    category_es: str | None = Field(default=None, max_length=100)
    serving_grams: float | None = Field(default=None, gt=0, le=10000)
    reference: str | None = Field(default=None, max_length=255)
    category: str | None = Field(default=None, max_length=100)
    preparation: str | None = Field(default=None, max_length=100)
    region: str | None = Field(default=None, max_length=100)
    aliases: list[str] | None = Field(default=None, max_length=20)
    fiber_g: float | None = Field(default=None, ge=0, le=1000)
    sugars_g: float | None = Field(default=None, ge=0, le=1000)
    saturated_fat_g: float | None = Field(default=None, ge=0, le=1000)
    sodium_mg: float | None = Field(default=None, ge=0, le=100000)
    cholesterol_mg: float | None = Field(default=None, ge=0, le=10000)
    potassium_mg: float | None = Field(default=None, ge=0, le=100000)
    calcium_mg: float | None = Field(default=None, ge=0, le=100000)
    iron_mg: float | None = Field(default=None, ge=0, le=10000)


class FoodResponse(FoodCreate):
    id: int
    source: str
    owner_id: int | None
    data_quality: str
    nutrient_basis: str
    energy_method: str | None
    source_dataset: str | None
    source_food_id: str | None
    source_url: str | None
    source_version: str | None
    imported_at: datetime | None

class FoodPortionResponse(Schema):
    id: int
    food_id: int
    name: str
    name_es: str | None
    grams: float
    is_default: bool


class TargetCreate(Macros):
    @model_validator(mode="after")
    def energy_consistent(self):
        energy = 4 * (self.protein_g + self.carbs_g) + 9 * self.fat_g
        if self.calories < 500 or abs(energy - self.calories) > self.calories * 0.1:
            raise ValueError("Calories must be >=500 and agree with macros within 10%")
        return self


class EstimateRequest(Schema):
    equation_sex: Literal["male", "female"]
    activity_factor: float = Field(ge=1.2, le=1.9)
    calorie_adjustment: int = Field(default=0, ge=-500, le=500)


class MealCreate(Schema):
    food_id: int = Field(gt=0)
    recorded_on: date
    meal: Literal["breakfast", "lunch", "dinner", "snack"]
    grams: float | None = Field(default=None, gt=0, le=10000)
    servings: float | None = Field(default=None, gt=0, le=100)
    portion_id: int | None = Field(default=None, gt=0)
    quantity: float | None = Field(default=None, gt=0, le=100)
    _date = field_validator("recorded_on")(not_future)

    @model_validator(mode="after")
    def validate_quantity_mode(self):
        modes = sum(value is not None for value in (self.grams, self.servings, self.portion_id))
        if modes != 1:
            raise ValueError("Especifica solo una opción: gramos, porciones o porción seleccionada")
        if self.portion_id is not None and self.quantity is None:
            raise ValueError("Indica la cantidad de porciones")
        if self.portion_id is None and self.quantity is not None:
            raise ValueError("La cantidad solo se usa al seleccionar una porción")
        return self


class MealResponse(Macros):
    id: int
    food_id: int
    food_name: str
    recorded_on: date
    meal: str
    grams: float
    portion_id: int | None = None
    portion_name: str | None = None
    quantity: float | None = None
    fiber_g: float | None
    sugars_g: float | None
    saturated_fat_g: float | None
    sodium_mg: float | None
    cholesterol_mg: float | None
    potassium_mg: float | None
    calcium_mg: float | None
    iron_mg: float | None


class DaySummary(Schema):
    recorded_on: date
    consumed: NutrientTotals
    target: Macros | None
    remaining: dict[str, float] | None
    entries: list[MealResponse]

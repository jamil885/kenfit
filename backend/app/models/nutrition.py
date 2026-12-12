from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from app.core.database import Base


class Food(Base):
    __tablename__ = "foods"
    __table_args__ = (
        CheckConstraint(
            "(calories IS NULL OR calories >= 0) "
            "AND (protein_g IS NULL OR protein_g >= 0) "
            "AND (carbs_g IS NULL OR carbs_g >= 0) "
            "AND (fat_g IS NULL OR fat_g >= 0)",
            name="ck_food_macros",
        ),
        CheckConstraint(
            "data_quality IN ('analytical', 'reference', 'calculated', 'label', 'estimated', 'user_provided')",
            name="ck_food_data_quality",
        ),
        CheckConstraint(
            "COALESCE(fiber_g, 0) >= 0 AND COALESCE(sugars_g, 0) >= 0 "
            "AND COALESCE(saturated_fat_g, 0) >= 0 AND COALESCE(sodium_mg, 0) >= 0 "
            "AND COALESCE(cholesterol_mg, 0) >= 0 AND COALESCE(potassium_mg, 0) >= 0 "
            "AND COALESCE(calcium_mg, 0) >= 0 AND COALESCE(iron_mg, 0) >= 0",
            name="ck_food_optional_nutrients_nonnegative",
        ),
        Index("uq_food_source_record", "source_dataset", "source_food_id", unique=True),
        Index("ix_foods_category", "category"),
        Index("ix_foods_data_quality", "data_quality"),
        Index("ix_foods_preparation", "preparation"),
        Index("ix_foods_region", "region"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(250))
    name_es: Mapped[str | None] = mapped_column(String(250))
    category_es: Mapped[str | None] = mapped_column(String(100))
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    source: Mapped[str] = mapped_column(String(20), default="USER")
    calories: Mapped[float | None] = mapped_column(Float, nullable=True)
    protein_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    carbs_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    fat_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    serving_grams: Mapped[float | None] = mapped_column(Float)
    reference: Mapped[str | None] = mapped_column(String(255))
    category: Mapped[str | None] = mapped_column(String(100))
    preparation: Mapped[str | None] = mapped_column(String(100))
    region: Mapped[str | None] = mapped_column(String(100))
    data_quality: Mapped[str] = mapped_column(String(20), default="user_provided")
    nutrient_basis: Mapped[str] = mapped_column(String(20), default="per_100g")
    energy_method: Mapped[str | None] = mapped_column(String(30))
    source_dataset: Mapped[str | None] = mapped_column(String(80))
    source_food_id: Mapped[str | None] = mapped_column(String(50))
    source_url: Mapped[str | None] = mapped_column(String(500))
    source_version: Mapped[str | None] = mapped_column(String(40))
    imported_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    aliases: Mapped[list | None] = mapped_column(JSON)
    fiber_g: Mapped[float | None] = mapped_column(Float)
    sugars_g: Mapped[float | None] = mapped_column(Float)
    saturated_fat_g: Mapped[float | None] = mapped_column(Float)
    sodium_mg: Mapped[float | None] = mapped_column(Float)
    cholesterol_mg: Mapped[float | None] = mapped_column(Float)
    potassium_mg: Mapped[float | None] = mapped_column(Float)
    calcium_mg: Mapped[float | None] = mapped_column(Float)
    iron_mg: Mapped[float | None] = mapped_column(Float)

class FoodPortion(Base):
    __tablename__ = "food_portions"
    __table_args__ = (
        CheckConstraint("grams > 0", name="ck_food_portion_grams_positive"),
        Index("uq_food_portion_source", "food_id", "source_portion_id", unique=True),
        Index("ix_food_portions_food", "food_id"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    food_id: Mapped[int] = mapped_column(ForeignKey("foods.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(150))
    name_es: Mapped[str | None] = mapped_column(String(150))
    grams: Mapped[float] = mapped_column(Float)
    is_default: Mapped[bool] = mapped_column(default=False)
    source_portion_id: Mapped[str | None] = mapped_column(String(50))


class NutritionTarget(Base):
    __tablename__ = "nutrition_targets"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    calories: Mapped[float] = mapped_column(Float)
    protein_g: Mapped[float] = mapped_column(Float)
    carbs_g: Mapped[float] = mapped_column(Float)
    fat_g: Mapped[float] = mapped_column(Float)


class MealEntry(Base):
    __tablename__ = "meal_entries"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    food_id: Mapped[int] = mapped_column(ForeignKey("foods.id"))
    food_name: Mapped[str] = mapped_column(String(250))
    portion_id: Mapped[int | None] = mapped_column(ForeignKey("food_portions.id", ondelete="SET NULL"))
    portion_name: Mapped[str | None] = mapped_column(String(150))
    quantity: Mapped[float | None] = mapped_column(Float)
    recorded_on: Mapped[date] = mapped_column(Date, index=True)
    meal: Mapped[str] = mapped_column(String(20))
    grams: Mapped[float] = mapped_column(Float)
    calories: Mapped[float] = mapped_column(Float)
    protein_g: Mapped[float] = mapped_column(Float)
    carbs_g: Mapped[float] = mapped_column(Float)
    fat_g: Mapped[float] = mapped_column(Float)
    fiber_g: Mapped[float | None] = mapped_column(Float)
    sugars_g: Mapped[float | None] = mapped_column(Float)
    saturated_fat_g: Mapped[float | None] = mapped_column(Float)
    sodium_mg: Mapped[float | None] = mapped_column(Float)
    cholesterol_mg: Mapped[float | None] = mapped_column(Float)
    potassium_mg: Mapped[float | None] = mapped_column(Float)
    calcium_mg: Mapped[float | None] = mapped_column(Float)
    iron_mg: Mapped[float | None] = mapped_column(Float)

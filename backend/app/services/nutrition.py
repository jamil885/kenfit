from datetime import date

from fastapi import HTTPException
from sqlalchemy import String, cast, func, or_, select

from app.models.fitness_profile import FitnessProfile
from app.models.nutrition import Food, FoodPortion, MealEntry, NutritionTarget
from app.services.content import save

MACROS = ("calories", "protein_g", "carbs_g", "fat_g")
NUTRIENTS = (
    "fiber_g",
    "sugars_g",
    "saturated_fat_g",
    "sodium_mg",
    "cholesterol_mg",
    "potassium_mg",
    "calcium_mg",
    "iron_mg",
)


def get_food(db, food_id, user_id):
    obj = db.scalar(
        select(Food).where(
            Food.id == food_id, or_(Food.owner_id == user_id, Food.source == "SYSTEM")
        )
    )
    if obj is None:
        raise HTTPException(404, "Alimento no encontrado")
    return obj


def list_foods(
    db,
    user_id,
    offset=0,
    limit=50,
    search=None,
    category=None,
    preparation=None,
    data_quality=None,
    region=None,
):
    stmt = select(Food).where(or_(Food.owner_id == user_id, Food.source == "SYSTEM"))
    if search:
        term = "%" + search.replace("%", "\\%").replace("_", "\\_") + "%"
        stmt = stmt.where(
            or_(
                Food.name.ilike(term, escape="\\"),
                Food.name_es.ilike(term, escape="\\"),
                cast(Food.aliases, String).ilike(term, escape="\\"),
            )
        )
    if category:
        stmt = stmt.where(or_(Food.category.ilike(category), Food.category_es.ilike(category)))
    if preparation:
        stmt = stmt.where(Food.preparation.ilike(preparation))
    if data_quality:
        stmt = stmt.where(Food.data_quality == data_quality)
    if region:
        stmt = stmt.where(Food.region.ilike("%" + region.replace("%", "\\%") + "%", escape="\\"))
    return list(
        db.scalars(
            stmt.order_by(
                func.lower(func.coalesce(Food.name_es, Food.name)),
                Food.id,
            )
            .offset(offset)
            .limit(limit)
        )
    )


def create_food(db, data, user_id):
    values = data.model_dump()
    return save(
        db,
        Food(
            **values,
            owner_id=user_id,
            source="USER",
            data_quality="user_provided",
            nutrient_basis="per_100g",
            source_dataset="USER_ENTRY",
        ),
    )


def update_food(db, food_id, data, user_id):
    obj = get_food(db, food_id, user_id)
    if obj.owner_id != user_id or obj.source != "USER":
        raise HTTPException(403, "Los alimentos de la plataforma son de solo lectura")
    for k, v in data.model_dump().items():
        setattr(obj, k, v)
    obj.data_quality = "user_provided"
    obj.nutrient_basis = "per_100g"
    obj.source_dataset = "USER_ENTRY"
    return save(db, obj)


def get_target(db, user_id):
    return db.scalar(select(NutritionTarget).where(NutritionTarget.user_id == user_id))


def set_target(db, data, user_id):
    obj = get_target(db, user_id)
    if obj is None:
        obj = NutritionTarget(user_id=user_id, **data.model_dump())
    else:
        for k, v in data.model_dump().items():
            setattr(obj, k, v)
    return save(db, obj)


def estimate(db, data, user_id):
    profile = db.scalar(select(FitnessProfile).where(FitnessProfile.user_id == user_id))
    if profile is None:
        raise HTTPException(409, "Primero debes crear tu perfil físico")
    today = date.today()
    age = (
        today.year
        - profile.birth_date.year
        - ((today.month, today.day) < (profile.birth_date.month, profile.birth_date.day))
    )
    if not 18 <= age <= 80:
        raise HTTPException(422, "Esta estimación está limitada a adultos de 18 a 80 años")
    bmr = (
        10 * profile.weight_kg
        + 6.25 * profile.height_cm
        - 5 * age
        + (5 if data.equation_sex == "male" else -161)
    )
    calories = round(bmr * data.activity_factor + data.calorie_adjustment)
    if calories < 1200 or calories > 5000:
        raise HTTPException(
            422, "La estimación está fuera del rango permitido; establece un objetivo revisado manualmente"
        )
    # Secondary goals influence macro allocation, never the calorie estimate.
    # This is a conservative planning heuristic for healthy adults, not a clinical prescription.
    primary = (profile.goal or "general_fitness").strip().lower().replace(" ", "_")
    secondary = {value.strip().lower().replace(" ", "_") for value in (profile.secondary_goals or [])}
    protein_priority = {"strength", "muscle_gain", "fat_loss", "hypertrophy"}
    if primary in protein_priority or secondary & protein_priority:
        protein_factor = 1.6
        macro_strategy = "Énfasis moderado en proteína por tu prioridad de fuerza, ganancia muscular o pérdida de grasa; las calorías estimadas no cambian."
    elif primary in {"endurance", "muscular_endurance"} or "endurance" in secondary:
        protein_factor = 1.4
        macro_strategy = "Distribución orientada a sostener el entrenamiento de resistencia; las calorías estimadas no cambian."
    else:
        protein_factor = 1.2
        macro_strategy = "Distribución general de referencia; las calorías estimadas no cambian."
    protein = min(round(profile.weight_kg * protein_factor, 1), round(calories * 0.35 / 4, 1))
    fat = round(calories * 0.30 / 9, 1)
    carbs = round(max(0, calories - 4 * protein - 9 * fat) / 4, 1)
    return {
        "calories": calories,
        "protein_g": protein,
        "carbs_g": carbs,
        "fat_g": fat,
        "resting_energy_estimate": round(bmr),
        "method": "Mifflin–St Jeor",
        "macro_strategy": macro_strategy,
        "notice": "General estimate for healthy adults; review and explicitly save targets. Not suitable for pregnancy or medical dietary management.",
    }


def list_food_portions(db, food_id, user_id):
    get_food(db, food_id, user_id)
    return list(db.scalars(select(FoodPortion).where(FoodPortion.food_id == food_id)
        .order_by(FoodPortion.is_default.desc(), FoodPortion.grams, FoodPortion.id)))


def create_meal(db, data, user_id):
    food = get_food(db, data.food_id, user_id)
    portion = None
    if data.portion_id is not None:
        portion = db.scalar(select(FoodPortion).where(
            FoodPortion.id == data.portion_id, FoodPortion.food_id == food.id
        ))
        if portion is None:
            raise HTTPException(404, "Porción no encontrada para este alimento")
    if data.servings is not None and food.serving_grams is None:
        raise HTTPException(422, "Este alimento no tiene una porción estándar; usa gramos o selecciona una porción")
    if any(getattr(food, key) is None for key in MACROS):
        raise HTTPException(
            422,
            "Este alimento tiene información nutricional incompleta y no se puede registrar",
        )
    if portion is not None:
        grams = portion.grams * data.quantity
    elif data.grams is not None:
        grams = data.grams
    else:
        grams = data.servings * food.serving_grams
    if grams > 10000:
        raise HTTPException(422, "La cantidad supera los 10 000 gramos")
    obj = MealEntry(
        user_id=user_id,
        food_id=food.id,
        food_name=food.name_es or food.name,
        portion_id=portion.id if portion else None,
        portion_name=(portion.name_es or portion.name) if portion else ("Porción estándar" if data.servings is not None else None),
        quantity=data.quantity if portion else data.servings,
        recorded_on=data.recorded_on,
        meal=data.meal,
        grams=grams,
        **{k: round(getattr(food, k) * grams / 100, 3) for k in MACROS},
        **{
            k: round(getattr(food, k) * grams / 100, 3) if getattr(food, k) is not None else None
            for k in NUTRIENTS
        },
    )
    return save(db, obj)


def day_summary(db, user_id, day):
    entries = list(
        db.scalars(
            select(MealEntry)
            .where(MealEntry.user_id == user_id, MealEntry.recorded_on == day)
            .order_by(MealEntry.id)
        )
    )
    consumed = {k: round(sum(getattr(x, k) for x in entries), 3) for k in MACROS}
    for nutrient in NUTRIENTS:
        values = [getattr(entry, nutrient) for entry in entries]
        consumed[nutrient] = (
            round(sum(values), 3)
            if not entries or all(value is not None for value in values)
            else None
        )
    target = get_target(db, user_id)
    remaining = {k: round(getattr(target, k) - consumed[k], 3) for k in MACROS} if target else None
    return {
        "recorded_on": day,
        "consumed": consumed,
        "target": target,
        "remaining": remaining,
        "entries": entries,
    }

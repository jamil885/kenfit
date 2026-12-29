from datetime import date, timedelta
from types import SimpleNamespace

import jwt
import pytest
from sqlalchemy import select

from app.core.config import settings
from app.core.database import SessionLocal
from app.engine.workout_generator import resolve_split_type, split_day_labels
from app.models import Exercise, User
from app.models.nutrition import FoodPortion
from app.seed import seed

PROFILE = {
    "birth_date": "2000-01-01",
    "gender": "male",
    "height_cm": 175,
    "weight_kg": 75,
    "fitness_level": "beginner",
    "goal": "general_fitness",
}
EXERCISE = {
    "name": "Custom squat",
    "discipline": "strength",
    "exercise_type": "movement",
    "equipment": "bodyweight",
}


def create_exercise(client, h):
    response = client.post("/exercises", json=EXERCISE, headers=h)
    assert response.status_code == 201, response.text
    return response.json()


def create_workout(client, h, exercise_id):
    data = {
        "name": "My workout",
        "discipline": "strength",
        "exercises": [
            {"exercise_id": exercise_id, "position": 1, "sets": 2, "reps": 8, "weight_kg": 20}
        ],
    }
    response = client.post("/workouts", json=data, headers=h)
    assert response.status_code == 201, response.text
    return response.json(), data


def test_auth_and_duplicate_email(client, accounts):
    assert client.get("/auth/me").status_code == 401
    assert client.get("/auth/me", headers=accounts[0]).json()["email"] == "u1@example.com"
    assert (
        client.post(
            "/auth/register",
            json={"name": "Other", "email": "U1@example.com", "password": "TestPassword123!"},
        ).status_code
        == 409
    )
    assert (
        client.post(
            "/auth/login", json={"email": "u1@example.com", "password": "WrongPassword"}
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/auth/login", json={"email": "U1@example.com", "password": "TestPassword123!"}
        ).status_code
        == 200
    )


def test_logout_revokes_access_tokens(client, accounts):
    headers = accounts[0]
    assert client.get("/auth/me", headers=headers).status_code == 200
    response = client.post("/auth/logout", headers=headers)
    assert response.status_code == 204
    assert client.get("/auth/me", headers=headers).status_code == 401


def test_login_attempts_are_rate_limited(client):
    payload = {"email": "unknown@example.com", "password": "WrongPassword"}
    for _ in range(10):
        assert client.post("/auth/login", json=payload).status_code == 401
    assert client.post("/auth/login", json=payload).status_code == 429


@pytest.mark.parametrize(
    "payload", [{"sub": "1"}, {"sub": "nope", "exp": 4102444800}, {"sub": "1", "exp": 1}]
)
def test_invalid_tokens(client, payload):
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm="HS256")
    assert client.get("/auth/me", headers={"Authorization": "Bearer " + token}).status_code == 401


def test_disabled_account(client, accounts):
    with SessionLocal() as db:
        u = db.scalar(select(User).where(User.email == "u1@example.com"))
        u.is_active = False
        db.commit()
    assert client.get("/auth/me", headers=accounts[0]).status_code == 401
    assert (
        client.post(
            "/auth/login", json={"email": "u1@example.com", "password": "TestPassword123!"}
        ).status_code
        == 401
    )



def test_gym_only_equipment_includes_gym_machines_and_cables():
    from app.services.recommendations import _normalized_equipment

    available = _normalized_equipment(["gym_only"])
    assert {"machine", "cable", "barbell", "dumbbell"} <= available
    assert "bodyweight" in available




def test_gym_catalog_seeder_is_idempotent():
    from app.seed_gym_catalog import seed_gym_catalog

    with SessionLocal() as db:
        seed_gym_catalog(db)
        db.commit()
        first = db.scalars(
            select(Exercise).where(
                Exercise.source == "SYSTEM",
                Exercise.equipment.in_(["machine", "cable"]),
            )
        ).all()
        seed_gym_catalog(db)
        db.commit()
        second = db.scalars(
            select(Exercise).where(
                Exercise.source == "SYSTEM",
                Exercise.equipment.in_(["machine", "cable"]),
            )
        ).all()
        assert len(first) >= 15
        assert len(second) == len(first)


def test_gym_machine_catalog_is_seeded(client, accounts):
    names = {item["name"] for item in client.get("/exercises", headers=accounts[0]).json()}
    assert {
        "Leg press",
        "Chest press machine",
        "Seated leg curl",
        "Leg extension",
        "Pec deck",
        "Shoulder press machine",
        "Seated row machine",
        "Assisted pull-up machine",
        "Cable triceps pushdown",
        "Cable biceps curl",
        "Cable face pull",
        "Hip abduction machine",
        "Hip adduction machine",
        "Calf raise machine",
        "Back extension machine",
    } <= names


def test_profiles_isolation_and_validation(client, accounts):
    h, other = accounts
    assert client.post("/fitness-profile", json=PROFILE, headers=h).status_code == 201
    assert client.post("/fitness-profile", json=PROFILE, headers=h).status_code == 409
    assert client.get("/fitness-profile", headers=other).status_code == 404
    assert (
        client.patch("/fitness-profile", json={"weight_kg": 80}, headers=h).json()["weight_kg"]
        == 80
    )
    assert client.patch("/fitness-profile", json={"weight_kg": None}, headers=h).status_code == 422
    assert (
        client.post(
            "/fitness-profile",
            json={**PROFILE, "birth_date": str(date.today() + timedelta(days=1))},
            headers=other,
        ).status_code
        == 422
    )


def test_profiles_support_one_primary_and_two_secondary_goals(client, accounts):
    headers = accounts[0]
    payload = {**PROFILE, "secondary_goals": ["fat_loss", "endurance"]}
    response = client.post("/fitness-profile", json=payload, headers=headers)
    assert response.status_code == 201, response.text
    assert response.json()["goal"] == "general_fitness"
    assert response.json()["secondary_goals"] == ["fat_loss", "endurance"]

    updated = client.patch(
        "/fitness-profile",
        json={"secondary_goals": ["muscle_gain"]},
        headers=headers,
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["secondary_goals"] == ["muscle_gain"]

    assert (
        client.patch(
            "/fitness-profile",
            json={"goal": "fat_loss", "secondary_goals": ["fat_loss"]},
            headers=headers,
        ).status_code
        == 422
    )
    assert (
        client.patch(
            "/fitness-profile",
            json={"secondary_goals": ["fat_loss", "strength", "endurance"]},
            headers=headers,
        ).status_code
        == 422
    )
    assert (
        client.patch(
            "/fitness-profile",
            json={"secondary_goals": ["strength", "strength"]},
            headers=headers,
        ).status_code
        == 422
    )


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
def test_exercise_ownership(client, accounts, method):
    h, other = accounts
    e = create_exercise(client, h)
    kwargs = {"headers": other}
    if method == "patch":
        kwargs["json"] = {"name": "Stolen"}
    assert getattr(client, method)(f"/exercises/{e['id']}", **kwargs).status_code == 404
    assert all(x["id"] != e["id"] for x in client.get("/exercises", headers=other).json())


def test_system_content_and_duplicate(client, accounts):
    h = accounts[0]
    e = client.get("/exercises", headers=h).json()[0]
    assert (
        client.patch(f"/exercises/{e['id']}", json={"name": "Edited"}, headers=h).status_code == 403
    )
    copy = client.post(f"/exercises/{e['id']}/duplicate", headers=h)
    assert copy.status_code == 201, copy.text
    assert copy.json()["parent_id"] == e["id"]
    assert copy.json()["source"] == "USER"
    assert (
        client.patch(
            f"/exercises/{copy.json()['id']}", json={"name": "Edited"}, headers=h
        ).status_code
        == 200
    )


@pytest.mark.parametrize("resource", ["workouts", "splits", "training-plans"])
def test_official_templates(client, accounts, resource):
    h = accounts[0]
    obj = client.get("/" + resource, headers=h).json()[0]
    assert client.delete(f"/{resource}/{obj['id']}", headers=h).status_code == 403
    response = client.post(f"/{resource}/{obj['id']}/duplicate", headers=h)
    assert response.status_code == 201, response.text
    assert response.json()["parent_id"] == obj["id"]


def test_invalid_muscles_roll_back(client, accounts):
    h = accounts[0]
    before = len(client.get("/exercises", headers=h).json())
    assert (
        client.post(
            "/exercises",
            json={**EXERCISE, "muscle_groups": [{"muscle_group_id": 999, "role": "primary"}]},
            headers=h,
        ).status_code
        == 422
    )
    assert len(client.get("/exercises", headers=h).json()) == before
    assert create_exercise(client, h)["name"] == EXERCISE["name"]
    assert client.patch("/exercises/1", json={"name": None}, headers=h).status_code == 422


def test_workouts_and_private_references(client, accounts):
    h, other = accounts
    e = create_exercise(client, h)
    w, data = create_workout(client, h, e["id"])
    assert client.post("/workouts", json=data, headers=other).status_code == 404
    assert client.get(f"/workouts/{w['id']}", headers=other).status_code == 404
    assert (
        client.put(f"/workouts/{w['id']}", json={**data, "name": "New name"}, headers=h).status_code
        == 200
    )
    assert (
        client.post(
            "/workouts", json={**data, "exercises": data["exercises"] * 2}, headers=h
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/workouts",
            json={
                **data,
                "exercises": [
                    {
                        "exercise_id": e["id"],
                        "position": 1,
                        "duration_seconds": 60,
                        "distance_meters": 100,
                    }
                ],
            },
            headers=h,
        ).status_code
        == 201
    )


@pytest.mark.parametrize("resource", ["splits", "training-plans"])
def test_structure_and_links(client, accounts, resource):
    h, other = accounts
    e = create_exercise(client, h)
    w, _ = create_workout(client, h, e["id"])
    data = {
        "name": "My split",
        "cycle_days": 7,
        "days": [{"day": 1, "workout_id": w["id"]}, {"day": 2}],
    }
    if resource == "training-plans":
        data = {
            "name": "My plan",
            "weeks": 4,
            "goal": "strength",
            "schedule": [{"week": 1, "day": 1, "workout_id": w["id"]}],
        }
    response = client.post("/" + resource, json=data, headers=h)
    assert response.status_code == 201, response.text
    ident = response.json()["id"]
    assert client.post("/" + resource, json=data, headers=other).status_code == 404
    assert (
        client.put(f"/{resource}/{ident}", json={**data, "name": "Updated"}, headers=h).status_code
        == 200
    )
    copy = client.post(f"/{resource}/{ident}/duplicate", headers=h)
    assert copy.status_code == 201, copy.text
    assert client.delete(f"/{resource}/{ident}", headers=h).status_code == 204
    assert client.get(f"/{resource}/{ident}", headers=h).status_code == 404


def test_workout_log_snapshots_and_progression(client, accounts):
    h, other = accounts
    e = create_exercise(client, h)
    w, data = create_workout(client, h, e["id"])
    log = {
        "workout_id": w["id"],
        "performed_on": str(date.today()),
        "results": [
            {"position": 1, "set_number": i, "reps": 8, "weight_kg": 20, "rpe": 7} for i in (1, 2)
        ],
    }
    response = client.post("/workout-logs", json=log, headers=h)
    assert response.status_code == 201, response.text
    ident = response.json()["id"]
    assert response.json()["results"][0]["prescribed_reps"] == 8
    assert client.get(f"/workout-logs/{ident}", headers=other).status_code == 404
    suggestion = client.post("/recommendations/progression", json={"log_id": ident}, headers=h)
    assert suggestion.json()["suggestions"][0]["suggested_weight_kg"] == 20.5
    data["exercises"][0]["reps"] = 12
    assert client.put(f"/workouts/{w['id']}", json=data, headers=h).status_code == 200
    assert (
        client.get(f"/workout-logs/{ident}", headers=h).json()["results"][0]["prescribed_reps"] == 8
    )
    assert (
        client.post(
            "/workout-logs",
            json={**log, "results": [{**log["results"][0], "position": 99}]},
            headers=h,
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/workout-logs", json={**log, "results": [], "status": "completed"}, headers=h
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/workout-logs", json={**log, "results": [], "status": "skipped"}, headers=h
        ).status_code
        == 201
    )
    assert client.delete(f"/exercises/{e['id']}", headers=h).status_code == 204
    assert client.get(f"/workout-logs/{ident}", headers=h).status_code == 200
    assert client.get("/progress/summary", headers=h).json()["workouts_completed"] == 1


def test_incomplete_sets_do_not_suggest_increase(client, accounts):
    h = accounts[0]
    e = create_exercise(client, h)
    w, _ = create_workout(client, h, e["id"])
    response = client.post(
        "/workout-logs",
        json={
            "workout_id": w["id"],
            "performed_on": str(date.today()),
            "results": [{"position": 1, "set_number": 1, "reps": 8, "weight_kg": 20, "rpe": 7}],
        },
        headers=h,
    )
    result = client.post(
        "/recommendations/progression", json={"log_id": response.json()["id"]}, headers=h
    ).json()
    assert result["suggestions"][0]["action"] == "repeat_and_review"


@pytest.mark.parametrize("discipline,days", [("strength", 3), ("running", 4), ("mobility", 2)])
def test_generator(client, accounts, discipline, days):
    h = accounts[0]
    client.post("/fitness-profile", json=PROFILE, headers=h)
    response = client.post(
        "/recommendations/training-plan",
        json={"discipline": discipline, "days_per_week": days, "weeks": 4},
        headers=h,
    )
    assert response.status_code == 201, response.text
    assert len(response.json()["schedule"]) == 4 * days
    assert response.json()["source"] == "USER"
    if discipline == "strength":
        assert (
            client.post(
                "/recommendations/training-plan", json={"days_per_week": 6}, headers=h
            ).status_code
            == 422
        )



def test_manual_split_selection_is_respected_and_validated(client, accounts):
    headers = accounts[0]
    profile = client.post(
        "/fitness-profile",
        json={**PROFILE, "fitness_level": "advanced", "goal": "muscle_gain", "days_per_week": 5},
        headers=headers,
    )
    assert profile.status_code == 201, profile.text
    plan = client.post(
        "/recommendations/training-plan",
        json={"split_type": "bro_split", "weeks": 4},
        headers=headers,
    )
    assert plan.status_code == 201, plan.text
    split_id = plan.json()["split_id"]
    split = client.get(f"/splits/{split_id}", headers=headers)
    assert split.status_code == 200, split.text
    assert split.json()["name"].startswith("Bro Split")
    assert [day["label"] for day in split.json()["days"]] == [
        "Chest", "Back", "Shoulders", "Legs", "Arms"
    ]
    assert client.post(
        "/recommendations/training-plan",
        json={"days_per_week": 4, "split_type": "ppl"},
        headers=headers,
    ).status_code == 422


def test_six_day_ppl_is_not_generated_for_beginners(client, accounts):
    headers = accounts[0]
    client.post(
        "/fitness-profile",
        json={**PROFILE, "days_per_week": 6, "fitness_level": "beginner"},
        headers=headers,
    )
    response = client.post(
        "/recommendations/training-plan",
        json={"split_type": "ppl", "weeks": 4},
        headers=headers,
    )
    assert response.status_code == 422


def test_gym_only_generator_uses_machine_exercises(client, accounts):
    headers = accounts[0]
    response = client.post(
        "/fitness-profile",
        json={**PROFILE, "available_equipment": ["gym_only"]},
        headers=headers,
    )
    assert response.status_code == 201, response.text
    plan = client.post(
        "/recommendations/training-plan",
        json={"discipline": "strength", "weeks": 4},
        headers=headers,
    )
    assert plan.status_code == 201, plan.text
    workout_id = plan.json()["schedule"][0]["workout_id"]
    workout = client.get(f"/workouts/{workout_id}", headers=headers).json()
    exercise_ids = [item["exercise_id"] for item in workout["exercises"]]
    all_exercises = client.get("/exercises?limit=100", headers=headers).json()
    selected = [item for item in all_exercises if item["id"] in exercise_ids]
    assert selected
    assert all(item["equipment"] in {"machine", "cable", "dumbbell", "barbell", "kettlebell"} for item in selected)


def test_generator_needs_profile(client, accounts):
    assert (
        client.post("/recommendations/training-plan", json={}, headers=accounts[0]).status_code
        == 409
    )


def test_food_and_meal_snapshots(client, accounts):
    h, other = accounts
    data = {
        "name": "My food",
        "calories": 200,
        "protein_g": 10,
        "carbs_g": 30,
        "fat_g": 4,
        "serving_grams": 50,
        "fiber_g": 2,
        "sodium_mg": 10,
    }
    food = client.post("/nutrition/foods", json=data, headers=h).json()
    assert client.get(f"/nutrition/foods/{food['id']}", headers=other).status_code == 404
    meal = {"food_id": food["id"], "recorded_on": str(date.today()), "meal": "lunch", "servings": 2}
    response = client.post("/nutrition/meals", json=meal, headers=h)
    assert response.status_code == 201, response.text
    assert response.json()["grams"] == 100
    assert response.json()["calories"] == 200
    assert response.json()["fiber_g"] == 2
    assert response.json()["sodium_mg"] == 10
    assert (
        client.put(
            f"/nutrition/foods/{food['id']}",
            json={**data, "calories": 250, "fiber_g": 3},
            headers=h,
        ).status_code
        == 200
    )
    summary = client.get(
        "/nutrition/summary", params={"recorded_on": str(date.today())}, headers=h
    ).json()
    assert summary["consumed"]["calories"] == 200
    assert summary["consumed"]["fiber_g"] == 2
    assert summary["consumed"]["sodium_mg"] == 10
    assert (
        client.delete(f"/nutrition/meals/{response.json()['id']}", headers=other).status_code == 404
    )
    assert (
        client.post("/nutrition/meals", json={**meal, "grams": 100}, headers=h).status_code == 422
    )
    assert client.post("/nutrition/meals", json=meal, headers=other).status_code == 404
    assert client.delete(f"/nutrition/meals/{response.json()['id']}", headers=h).status_code == 204
    assert (
        client.get(
            "/nutrition/summary", params={"recorded_on": str(date.today())}, headers=h
        ).json()["consumed"]["calories"]
        == 0
    )


def test_food_portion_meal_calculation_and_snapshot(client, accounts):
    h = accounts[0]
    food_payload = {
        "name": "Oats",
        "name_es": "Avena",
        "calories": 200,
        "protein_g": 10,
        "carbs_g": 30,
        "fat_g": 5,
    }
    food_response = client.post("/nutrition/foods", json=food_payload, headers=h)
    assert food_response.status_code == 201, food_response.text
    food = food_response.json()

    with SessionLocal() as db:
        portion = FoodPortion(
            food_id=food["id"],
            name="one cup",
            name_es="taza",
            grams=50,
            source_portion_id="portion-test-1",
            is_default=True,
        )
        db.add(portion)
        db.commit()
        db.refresh(portion)
        portion_id = portion.id

    portions_response = client.get(f"/nutrition/foods/{food['id']}/portions", headers=h)
    assert portions_response.status_code == 200, portions_response.text
    assert portions_response.json()[0]["name_es"] == "taza"

    meal_response = client.post(
        "/nutrition/meals",
        json={
            "food_id": food["id"],
            "recorded_on": str(date.today()),
            "meal": "breakfast",
            "portion_id": portion_id,
            "quantity": 1.5,
        },
        headers=h,
    )
    assert meal_response.status_code == 201, meal_response.text
    meal = meal_response.json()
    assert meal["food_name"] == "Avena"
    assert meal["portion_name"] == "taza"
    assert meal["quantity"] == 1.5
    assert meal["grams"] == 75
    assert meal["calories"] == 150
    assert meal["protein_g"] == 7.5
    assert meal["carbs_g"] == 22.5
    assert meal["fat_g"] == 3.75

    # Later food edits must not rewrite the historical meal snapshot.
    update_response = client.put(
        f"/nutrition/foods/{food['id']}",
        json={**food_payload, "calories": 300, "name_es": "Avena actualizada"},
        headers=h,
    )
    assert update_response.status_code == 200, update_response.text
    saved_meal = client.get(
        "/nutrition/summary",
        params={"recorded_on": str(date.today())},
        headers=h,
    ).json()["entries"][0]
    assert saved_meal["food_name"] == "Avena"
    assert saved_meal["portion_name"] == "taza"
    assert saved_meal["calories"] == 150

    # A portion belonging to another food cannot be used for this food.
    other_food = client.post(
        "/nutrition/foods",
        json={**food_payload, "name": "Other oats"},
        headers=h,
    ).json()
    assert client.post(
        "/nutrition/meals",
        json={
            "food_id": other_food["id"],
            "recorded_on": str(date.today()),
            "meal": "breakfast",
            "portion_id": portion_id,
            "quantity": 1,
        },
        headers=h,
    ).status_code == 404


def test_targets_and_estimation(client, accounts):
    h, other = accounts
    assert client.get("/nutrition/targets", headers=h).status_code == 404
    target = {"calories": 2000, "protein_g": 125, "carbs_g": 225, "fat_g": 66.7}
    assert client.put("/nutrition/targets", json=target, headers=h).status_code == 200
    assert client.get("/nutrition/targets", headers=other).status_code == 404
    assert (
        client.put(
            "/nutrition/targets",
            json={**target, "protein_g": 0, "carbs_g": 0, "fat_g": 0},
            headers=h,
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/nutrition/estimate", json={"equation_sex": "male", "activity_factor": 1.2}, headers=h
        ).status_code
        == 409
    )
    client.post("/fitness-profile", json=PROFILE, headers=h)
    response = client.post(
        "/nutrition/estimate", json={"equation_sex": "male", "activity_factor": 1.2}, headers=h
    )
    assert response.status_code == 200, response.text
    values = {k: response.json()[k] for k in target}
    assert client.put("/nutrition/targets", json=values, headers=h).status_code == 200


def test_secondary_goals_adjust_macro_mix_without_changing_calories(client, accounts):
    headers = accounts[0]
    client.post("/fitness-profile", json=PROFILE, headers=headers)
    request = {"equation_sex": "male", "activity_factor": 1.2}
    baseline = client.post("/nutrition/estimate", json=request, headers=headers)
    assert baseline.status_code == 200, baseline.text
    updated = client.patch(
        "/fitness-profile",
        json={"secondary_goals": ["muscle_gain"]},
        headers=headers,
    )
    assert updated.status_code == 200, updated.text
    priority = client.post("/nutrition/estimate", json=request, headers=headers)
    assert priority.status_code == 200, priority.text
    assert priority.json()["calories"] == baseline.json()["calories"]
    assert priority.json()["protein_g"] > baseline.json()["protein_g"]
    assert "proteína" in priority.json()["macro_strategy"].lower()
    assert abs(
        4 * (priority.json()["protein_g"] + priority.json()["carbs_g"])
        + 9 * priority.json()["fat_g"]
        - priority.json()["calories"]
    ) <= priority.json()["calories"] * 0.01


def test_weight_upsert_and_progress(client, accounts):
    h = accounts[0]
    today = str(date.today())
    yesterday = str(date.today() - timedelta(days=1))
    assert (
        client.put(
            "/progress/weight", json={"recorded_on": yesterday, "weight_kg": 80}, headers=h
        ).status_code
        == 200
    )
    client.put("/progress/weight", json={"recorded_on": today, "weight_kg": 79}, headers=h)
    client.put("/progress/weight", json={"recorded_on": today, "weight_kg": 78}, headers=h)
    assert len(client.get("/progress/weight", headers=h).json()) == 2
    assert client.get("/progress/summary", headers=h).json()["weight_change_kg"] == -2
    assert (
        client.put(
            "/progress/weight",
            json={"recorded_on": str(date.today() + timedelta(days=1)), "weight_kg": 78},
            headers=h,
        ).status_code
        == 422
    )


def test_seed_idempotency(client):
    with SessionLocal() as db:
        before = len(list(db.scalars(select(Exercise))))
        seed(db)
        seed(db)
        assert len(list(db.scalars(select(Exercise)))) == before


def test_openapi_and_pagination(client, accounts):
    assert client.get("/openapi.json").status_code == 200
    assert len(client.get("/exercises?limit=2", headers=accounts[0]).json()) == 2
    assert client.get("/exercises?limit=1000", headers=accounts[0]).status_code == 422
    assert client.get("/health/database").json()["test"] == 1


def test_onboarding_preferences_drive_generator(client, accounts):
    h = accounts[0]
    response = client.post(
        "/fitness-profile",
        json={
            **PROFILE,
            "days_per_week": 2,
            "session_minutes": 10,
            "preferred_discipline": "running",
        },
        headers=h,
    )
    assert response.status_code == 201, response.text
    plan = client.post("/recommendations/training-plan", json={}, headers=h)
    assert plan.status_code == 201, plan.text
    assert len(plan.json()["schedule"]) == 8
    workout = client.get(f"/workouts/{plan.json()['schedule'][0]['workout_id']}", headers=h).json()
    assert workout["exercises"][0]["duration_seconds"] == 600
    assert (
        client.patch(
            "/fitness-profile", json={"preferred_discipline": "cycling"}, headers=h
        ).status_code
        == 200
    )
    assert client.post("/recommendations/training-plan", json={}, headers=h).status_code == 422


def test_mass_assignment_is_rejected(client, accounts):
    h = accounts[0]
    assert (
        client.post(
            "/exercises", json={**EXERCISE, "source": "SYSTEM", "owner_id": 2}, headers=h
        ).status_code
        == 422
    )
    assert client.patch("/fitness-profile", json={"user_id": 2}, headers=h).status_code == 422


def test_custom_discipline_catalog(client, accounts):
    h = accounts[0]
    response = client.post("/exercises", json={**EXERCISE, "discipline": "sport_custom"}, headers=h)
    assert response.status_code == 201, response.text
    assert any(
        x["code"] == "sport_custom" for x in client.get("/exercises/disciplines", headers=h).json()
    )


def test_estimate_equation_and_requires_explicit_save(client, accounts):
    h = accounts[0]
    client.post("/fitness-profile", json=PROFILE, headers=h)
    today = date.today()
    age = today.year - 2000 - ((today.month, today.day) < (1, 1))
    for sex, constant in (("male", 5), ("female", -161)):
        estimate = client.post(
            "/nutrition/estimate", json={"equation_sex": sex, "activity_factor": 1.2}, headers=h
        )
        assert estimate.status_code == 200, estimate.text
        assert estimate.json()["calories"] == round(
            (10 * 75 + 6.25 * 175 - 5 * age + constant) * 1.2
        )
    assert client.get("/nutrition/targets", headers=h).status_code == 404


def test_failed_update_keeps_old_prescription(client, accounts):
    h, other = accounts
    e = create_exercise(client, h)
    w, data = create_workout(client, h, e["id"])
    foreign = create_exercise(client, other)
    data["exercises"][0]["exercise_id"] = foreign["id"]
    assert client.put(f"/workouts/{w['id']}", json=data, headers=h).status_code == 404
    assert (
        client.get(f"/workouts/{w['id']}", headers=h).json()["exercises"][0]["exercise_id"]
        == e["id"]
    )


def test_food_catalog_provenance_nutrients_and_filters(client, accounts):
    h, other = accounts
    payload = {
        "name": "Plátano maduro",
        "calories": 122,
        "protein_g": 1.3,
        "carbs_g": 31.9,
        "fat_g": 0.4,
        "serving_grams": 120,
        "category": "Frutas",
        "preparation": "crudo",
        "region": "Panamá",
        "aliases": ["banana", "plantain"],
        "fiber_g": 2.3,
        "sugars_g": 15,
        "sodium_mg": 4,
    }
    response = client.post("/nutrition/foods", json=payload, headers=h)
    assert response.status_code == 201, response.text
    food = response.json()
    assert food["data_quality"] == "user_provided"
    assert food["source_dataset"] == "USER_ENTRY"
    assert food["nutrient_basis"] == "per_100g"
    assert food["fiber_g"] == 2.3
    assert food["calcium_mg"] is None
    assert (
        client.get(
            "/nutrition/foods",
            params={
                "search": "plantain",
                "category": "Frutas",
                "preparation": "crudo",
                "region": "Panamá",
                "data_quality": "user_provided",
            },
            headers=h,
        ).json()[0]["id"]
        == food["id"]
    )
    assert client.get("/nutrition/foods", params={"search": "Plátano"}, headers=other).json() == []
    assert (
        client.post(
            "/nutrition/foods", json={**payload, "data_quality": "analytical"}, headers=h
        ).status_code
        == 422
    )


def test_legacy_demo_foods_are_explicitly_estimated(client, accounts):
    foods = client.get(
        "/nutrition/foods", params={"data_quality": "estimated"}, headers=accounts[0]
    ).json()
    assert foods
    assert all(food["source_dataset"] == "LEGACY_DEMO" for food in foods)
    assert all(food["nutrient_basis"] == "per_100g" for food in foods)


def test_missing_food_nutrients_are_not_counted_as_zero(client, accounts):
    h = accounts[0]
    complete = client.post(
        "/nutrition/foods",
        json={
            "name": "Food with fiber data",
            "calories": 100,
            "protein_g": 5,
            "carbs_g": 10,
            "fat_g": 2,
            "fiber_g": 4,
        },
        headers=h,
    ).json()
    incomplete = client.post(
        "/nutrition/foods",
        json={
            "name": "Food without fiber data",
            "calories": 100,
            "protein_g": 5,
            "carbs_g": 10,
            "fat_g": 2,
        },
        headers=h,
    ).json()
    for food in (complete, incomplete):
        response = client.post(
            "/nutrition/meals",
            json={
                "food_id": food["id"],
                "recorded_on": str(date.today()),
                "meal": "lunch",
                "grams": 100,
            },
            headers=h,
        )
        assert response.status_code == 201, response.text
    summary = client.get(
        "/nutrition/summary",
        params={"recorded_on": str(date.today())},
        headers=h,
    ).json()
    assert summary["consumed"]["fiber_g"] is None


def test_split_selection_respects_frequency_and_experience():
    assert resolve_split_type(SimpleNamespace(discipline="strength", days_per_week=3, split_type="auto"), "beginner", "muscle_gain") == "full_body"
    assert resolve_split_type(SimpleNamespace(discipline="strength", days_per_week=4, split_type="auto"), "beginner", "general_fitness") == "upper_lower"
    assert resolve_split_type(SimpleNamespace(discipline="strength", days_per_week=6, split_type="auto"), "intermediate", "strength") == "ppl"
    assert resolve_split_type(SimpleNamespace(discipline="strength", days_per_week=6, split_type="auto"), "advanced", "muscle_gain") == "arnold"
    assert resolve_split_type(SimpleNamespace(discipline="strength", days_per_week=5, split_type="auto"), "advanced", "muscle_gain") == "bro_split"
    assert split_day_labels("ppl", 6) == ["Push", "Pull", "Legs", "Push", "Pull", "Legs"]


def test_split_selection_rejects_unsafe_frequency_or_level():
    with pytest.raises(ValueError):
        resolve_split_type(SimpleNamespace(discipline="strength", days_per_week=4, split_type="ppl"), "beginner", "strength")
    with pytest.raises(ValueError):
        resolve_split_type(SimpleNamespace(discipline="strength", days_per_week=6, split_type="arnold"), "beginner", "muscle_gain")

 
def test_secondary_endurance_goal_adds_aerobic_finisher(client, accounts):
    h = accounts[0]
    response = client.post(
        "/fitness-profile",
        json={
            **PROFILE,
            "goal": "muscle_gain",
            "secondary_goals": ["endurance"],
            "days_per_week": 2,
            "preferred_discipline": "strength",
            "available_equipment": ["bodyweight"],
        },
        headers=h,
    )
    assert response.status_code == 201, response.text
    plan = client.post("/recommendations/training-plan", json={}, headers=h)
    assert plan.status_code == 201, plan.text
    workout_id = plan.json()["schedule"][0]["workout_id"]
    workout = client.get(f"/workouts/{workout_id}", headers=h).json()
    assert len(workout["exercises"]) >= 2
    aerobic = client.get(
        f"/exercises/{workout['exercises'][-1]['exercise_id']}", headers=h
    ).json()
    assert aerobic["discipline"] == "endurance"
    assert workout["exercises"][-1]["duration_seconds"] >= 300

 
def test_expanded_multidiscipline_catalog_is_seeded():
    from app.seed_gym_catalog import seed_gym_catalog

    with SessionLocal() as db:
        seed_gym_catalog(db)
        db.commit()
        names = {
            item.name
            for item in db.scalars(
                select(Exercise).where(
                    Exercise.source == "SYSTEM",
                    Exercise.name.in_([
                        "Barbell back squat",
                        "Ring row",
                        "Tempo run",
                        "Thoracic rotation",
                        "Endurance long interval",
                    ]),
                )
            )
        }
    assert names == {
        "Barbell back squat",
        "Ring row",
        "Tempo run",
        "Thoracic rotation",
        "Endurance long interval",
    }


def test_secondary_strength_and_hypertrophy_goals_adjust_accessory_prescriptions():
    from app.engine.workout_generator import apply_secondary_goal_adjustments

    compound = SimpleNamespace(modality="squat")
    strength_focus = apply_secondary_goal_adjustments(
        {"sets": 3, "reps": 10, "rest_seconds": 90},
        compound,
        "muscle_gain",
        ["strength"],
    )
    assert strength_focus["reps"] == 6
    assert strength_focus["rest_seconds"] == 150

    accessory = SimpleNamespace(modality="elbow_flexion")
    hypertrophy_focus = apply_secondary_goal_adjustments(
        {"sets": 2, "reps": 5, "rest_seconds": 180},
        accessory,
        "strength",
        ["muscle_gain"],
    )
    assert hypertrophy_focus["sets"] == 3
    assert hypertrophy_focus["reps"] == 10
    assert hypertrophy_focus["rest_seconds"] == 90

 
def test_hybrid_plan_combines_strength_aerobic_mobility_and_conditioning(client, accounts):
    headers = accounts[0]
    response = client.post(
        "/fitness-profile",
        json={
            **PROFILE,
            "preferred_discipline": "hybrid",
            "days_per_week": 2,
            "available_equipment": ["bodyweight"],
        },
        headers=headers,
    )
    assert response.status_code == 201, response.text
    plan = client.post("/recommendations/training-plan", json={}, headers=headers)
    assert plan.status_code == 201, plan.text
    workout_id = plan.json()["schedule"][0]["workout_id"]
    workout = client.get(f"/workouts/{workout_id}", headers=headers).json()
    exercise_types = set()
    for item in workout["exercises"]:
        exercise = client.get(f"/exercises/{item['exercise_id']}", headers=headers).json()
        exercise_types.add(exercise["exercise_type"])
    assert {"resistance", "endurance", "mobility", "interval"} <= exercise_types

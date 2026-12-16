from types import SimpleNamespace

from app.engine.progression import suggest


def result(**overrides):
    values = {
        "position": 1,
        "exercise_id": 10,
        "set_number": 1,
        "reps": 8,
        "weight_kg": 20,
        "rpe": 7,
        "prescribed_sets": 2,
        "prescribed_reps": 8,
        "prescribed_weight_kg": 20,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def log(*results, status="completed"):
    return SimpleNamespace(id=99, status=status, results=list(results))


def test_suggests_small_load_review_only_after_all_sets_are_met():
    response = suggest(log(result(set_number=1), result(set_number=2)))
    item = response["suggestions"][0]

    assert item["action"] == "review_increase"
    assert item["suggested_weight_kg"] == 20.5
    assert "Advisory only" in item["notice"]


def test_does_not_progress_when_a_set_is_missing():
    response = suggest(log(result(set_number=1)))
    assert response["suggestions"][0]["action"] == "repeat_and_review"
    assert response["suggestions"][0]["suggested_weight_kg"] is None


def test_does_not_progress_without_effort_data():
    response = suggest(
        log(result(set_number=1, rpe=None), result(set_number=2, rpe=7))
    )
    assert response["suggestions"][0]["action"] == "repeat_and_review"


def test_does_not_progress_after_a_partial_session():
    response = suggest(
        log(result(set_number=1), result(set_number=2), status="partial")
    )
    assert response["suggestions"][0]["action"] == "repeat_and_review"


def test_does_not_recommend_kg_for_bodyweight_or_unloaded_prescriptions():
    response = suggest(
        log(
            result(set_number=1, prescribed_weight_kg=None),
            result(set_number=2, prescribed_weight_kg=None),
        )
    )
    item = response["suggestions"][0]
    assert item["action"] == "repeat_and_review"
    assert item["suggested_weight_kg"] is None


def test_does_not_progress_if_repetitions_are_below_target():
    response = suggest(
        log(
            result(set_number=1, reps=8),
            result(set_number=2, reps=6),
        )
    )
    assert response["suggestions"][0]["action"] == "repeat_and_review"

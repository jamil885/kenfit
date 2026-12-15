from types import SimpleNamespace

from app.engine.workout_generator import build_workouts


def request(discipline="strength", days=3):
    return SimpleNamespace(discipline=discipline, days_per_week=days)


def exercises():
    return [SimpleNamespace(id=1), SimpleNamespace(id=2)]


def test_strength_hypertrophy_goal_uses_goal_specific_prescription():
    workouts = build_workouts(
        request(), exercises(), "beginner", session_minutes=45, goal="hypertrophy"
    )
    prescription = workouts[0].exercises[0]
    assert prescription.sets == 2
    assert prescription.reps == 10
    assert prescription.rest_seconds == 120
    assert "RIR" in prescription.intensity
    assert "2–3 reps in reserve" in prescription.notes


def test_strength_short_session_uses_minimum_practical_set_count():
    workouts = build_workouts(
        request(), exercises(), "intermediate", session_minutes=15, goal="strength"
    )
    assert workouts[0].exercises[0].sets == 1


def test_endurance_goal_uses_higher_repetition_target_and_shorter_rest():
    workouts = build_workouts(
        request(), exercises(), "beginner", session_minutes=45, goal="muscular_endurance"
    )
    prescription = workouts[0].exercises[0]
    assert prescription.reps == 15
    assert prescription.rest_seconds == 60


def test_running_template_is_explicitly_easy_and_conversational():
    workouts = build_workouts(
        request("running", 4), exercises(), "beginner", session_minutes=45
    )
    prescription = workouts[0].exercises[0]
    assert prescription.duration_seconds == 900
    assert "Talk test" in prescription.intensity
    assert "walk breaks" in prescription.notes


def test_mobility_template_does_not_force_end_range():
    workouts = build_workouts(
        request("mobility", 2), exercises(), "beginner", session_minutes=30
    )
    assert "pain-free" in workouts[0].exercises[0].intensity
    assert "never force painful" in workouts[0].exercises[0].notes

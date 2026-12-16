from app.engine.multisport_programming import (
    build_discipline_blueprint,
    calisthenics_session,
    cycling_session,
    exercise_code_from_name,
    hybrid_week,
    life_stage_guidance,
    performance_metrics,
    periodize,
    power_session,
    volume_status,
    weekly_muscle_volume,
    weightlifting_session,
)


def test_periodization_contains_accumulation_build_intensification_and_deload():
    weeks = periodize(4, "hypertrophy")
    assert [x.phase for x in weeks] == [
        "accumulation", "build", "intensification", "deload"
    ]
    assert weeks[3].set_multiplier < weeks[2].set_multiplier


def test_weekly_volume_counts_primary_and_secondary_muscles():
    volume = weekly_muscle_volume([
        {"exercises": [
            {"exercise_code": "push_up", "sets": 3, "effort_rpe": 8}
        ]}
    ])
    assert volume["chest"] == 3
    assert volume["triceps"] == 1.5
    assert volume["shoulders"] == 1.5


def test_low_effort_sets_do_not_count_as_hard_sets():
    volume = weekly_muscle_volume([
        {"exercises": [
            {"exercise_code": "push_up", "sets": 3, "effort_rpe": 5}
        ]}
    ])
    assert volume
    assert all(value == 0 for value in volume.values())


def test_cycling_generator_uses_rpe_not_guessed_ftp():
    plan = cycling_session("threshold", "beginner", 40)
    assert plan["discipline"] == "cycling"
    assert "RPE 7-8" in plan["main"][0]["effort"]
    assert "FTP" in plan["progression"]


def test_calisthenics_includes_regressions_and_progressions():
    plan = calisthenics_session("beginner")
    assert all("regression" in x and "progression" in x for x in plan)


def test_weightlifting_is_technique_first_and_not_max_based():
    plan = weightlifting_session("beginner")
    assert any(x["exercise_code"] == "hang_power_clean" for x in plan)
    assert all("RPE" in x["effort"] for x in plan)


def test_power_stops_on_quality_loss():
    plan = power_session("beginner")
    assert all("quality_rule" in x for x in plan)


def test_hybrid_schedule_separates_hard_endurance_from_lower_strength():
    week = hybrid_week(4)
    assert week[0]["focus"] == "strength_lower"
    assert week[1]["intensity"] == "low"
    assert week[3]["focus"] == "quality_endurance"


def test_performance_summary_reports_descriptive_load_and_not_injury_prediction():
    summary = performance_metrics([
        {"duration_minutes": 30, "session_rpe": 6, "distance_meters": 5000},
        {"duration_minutes": 40, "session_rpe": 7, "distance_meters": 7000},
    ])
    assert summary["weekly_load"] == 460
    assert "not a validated injury-risk score" in summary["notice"]


def test_pregnancy_guidance_does_not_claim_medical_clearance():
    guidance = life_stage_guidance("pregnancy")
    assert "obstetric clearance" in " ".join(guidance["programming"])
    assert "must not prescribe" in guidance["guardrail"]


def test_postpartum_and_menopause_modules_are_available():
    assert life_stage_guidance("postpartum")["stage"] == "postpartum"
    assert life_stage_guidance("menopause")["stage"] == "menopause"


def test_blueprint_exposes_weekly_periodization_for_each_supported_new_discipline():
    for discipline in ("cycling", "calisthenics", "weightlifting", "power", "conditioning", "hybrid"):
        result = build_discipline_blueprint(discipline, weeks=4)
        assert result["discipline"] == discipline
        assert len(result["weeks"]) == 4
        assert len(result["weekly_schedule"]) == 4
        assert result["weekly_schedule"][3]["phase"] == "deload"



def test_seeded_exercise_names_map_to_taxonomy():
    assert exercise_code_from_name("Incline push-up") == "incline_push_up"
    assert exercise_code_from_name("Bodyweight squat") == "bodyweight_squat"
    assert exercise_code_from_name("Uncatalogued custom movement") is None

from datetime import date
from types import SimpleNamespace

from app.engine.advanced_training import (
    catalogue_for,
    life_stage_guidance,
    periodization_week,
    summarize_performance,
)


def test_catalogue_has_dedicated_modalities_and_movement_classification():
    cycling = catalogue_for("cycling")
    calisthenics = catalogue_for("calisthenics")
    weightlifting = catalogue_for("weightlifting")
    power = catalogue_for("power")
    hybrid = catalogue_for("hybrid")

    assert {item["modality"] for item in cycling} >= {
        "warm_up", "aerobic_base", "tempo", "vo2_interval", "cool_down"
    }
    assert any(item["modality"] == "vertical_pull" for item in calisthenics)
    assert any(item["exercise_type"] == "olympic_technique" for item in weightlifting)
    assert any(item["exercise_type"] == "plyometric" for item in power)
    assert any(item["exercise_type"] == "endurance" for item in hybrid)


def test_weekly_periodization_has_build_and_deload_or_taper():
    assert periodization_week(1, 8, "strength", "strength")["phase"] == "base"
    assert periodization_week(4, 8, "strength", "strength")["phase"] == "deload"
    assert periodization_week(8, 8, "cycling", "endurance")["phase"] == "taper"
    assert periodization_week(8, 8, "strength", "strength")["volume_factor"] < 1


def test_life_stage_modules_are_separate_and_do_not_clear_training():
    for stage in ("pregnancy", "postpartum", "perimenopause", "menopause"):
        guidance = life_stage_guidance(stage)
        assert guidance["stage"] == stage
        assert guidance["programming_status"] == "educational_only_no_auto_clearance"
        assert guidance["safety_boundary"]
    postpartum = life_stage_guidance("postpartum", 4)
    assert any("4 meses" in line for line in postpartum["principles"])


def test_performance_summary_uses_only_reported_metrics():
    logs = [
        SimpleNamespace(
            status="completed", performed_on=date(2026, 12, 1), workout_name="Cycling", duration_seconds=1800, session_rpe=7,
            average_heart_rate_bpm=145, max_heart_rate_bpm=175, average_power_w=180, normalized_power_w=190,
            cadence_rpm=88, elevation_gain_m=250,
        ),
        SimpleNamespace(
            status="partial", performed_on=date(2026, 12, 2), workout_name="Cycling", duration_seconds=900, session_rpe=8,
            average_heart_rate_bpm=160, average_power_w=200,
            cadence_rpm=90, elevation_gain_m=100,
        ),
    ]
    result = summarize_performance(logs)
    assert result["sessions"] == 1
    assert result["duration_seconds"] == 1800
    assert result["mean_session_rpe"] == 7
    assert result["mean_power_w"] == 180
    assert result["total_srpe_load_au"] == 210
    assert result["weekly_srpe_load"][0]["load_au"] == 210
    assert len(result["recent_sessions"]) == 1
    assert result["mean_heart_rate_bpm"] == 145

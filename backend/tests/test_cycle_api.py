from datetime import date, timedelta

import pytest


@pytest.fixture
def cycle_user(accounts):
    return accounts[0]


def test_cycle_is_opt_in_and_private(client, accounts):
    first, second = accounts
    assert client.get("/cycle/settings", headers=first).json() is None
    assert client.get("/cycle/overview", headers=first).json()["enabled"] is False

    saved = client.put(
        "/cycle/settings",
        headers=first,
        json={
            "enabled": True,
            "average_cycle_length": 28,
            "average_period_length": 5,
        },
    )
    assert saved.status_code == 200
    assert client.get("/cycle/settings", headers=second).json() is None


def test_cycle_period_crud_and_user_isolation(client, accounts):
    first, second = accounts
    start = date.today() - timedelta(days=5)
    created = client.post(
        "/cycle/periods",
        headers=first,
        json={"start_date": start.isoformat(), "end_date": None},
    )
    assert created.status_code == 201, created.text
    period_id = created.json()["id"]

    assert client.get("/cycle/periods", headers=second).json() == []
    assert client.patch(
        f"/cycle/periods/{period_id}",
        headers=second,
        json={"start_date": start.isoformat(), "end_date": None},
    ).status_code == 404

    updated = client.patch(
        f"/cycle/periods/{period_id}",
        headers=first,
        json={
            "start_date": start.isoformat(),
            "end_date": (start + timedelta(days=4)).isoformat(),
        },
    )
    assert updated.status_code == 200
    assert updated.json()["end_date"] == (start + timedelta(days=4)).isoformat()


def test_cycle_rejects_overlapping_periods(client, cycle_user):
    start = date.today() - timedelta(days=10)
    one = client.post(
        "/cycle/periods",
        headers=cycle_user,
        json={
            "start_date": start.isoformat(),
            "end_date": (start + timedelta(days=3)).isoformat(),
        },
    )
    assert one.status_code == 201
    two = client.post(
        "/cycle/periods",
        headers=cycle_user,
        json={"start_date": (start + timedelta(days=2)).isoformat()},
    )
    assert two.status_code == 422


def test_daily_logs_are_validated_private_and_editable(client, accounts):
    first, second = accounts
    today = date.today().isoformat()
    created = client.post(
        "/cycle/daily-logs",
        headers=first,
        json={
            "recorded_on": today,
            "symptoms": ["cramps", "fatigue"],
            "energy_level": 2,
            "pain_level": 3,
            "training_readiness": 2,
            "sleep_quality": 2,
            "stress_level": 4,
            "recovery_level": 2,
            "symptom_impact": 3,
        },
    )
    assert created.status_code == 201, created.text
    log_id = created.json()["id"]
    assert created.json()["training_readiness"] == 2
    assert client.get("/cycle/daily-logs", headers=second).json() == []
    assert client.patch(
        f"/cycle/daily-logs/{log_id}",
        headers=second,
        json={
            "recorded_on": today,
            "symptoms": [],
            "energy_level": 4,
            "pain_level": 0,
        },
    ).status_code == 404

    updated = client.patch(
        f"/cycle/daily-logs/{log_id}",
        headers=first,
        json={
            "recorded_on": today,
            "symptoms": [],
            "energy_level": 4,
            "pain_level": 0,
        },
    )
    assert updated.status_code == 200
    assert updated.json()["energy_level"] == 4


def test_cycle_recommendations_use_recent_wellbeing_not_estimated_phase(client, cycle_user):
    client.put(
        "/cycle/settings",
        headers=cycle_user,
        json={"enabled": True, "average_cycle_length": 28, "average_period_length": 5},
    )
    client.post(
        "/cycle/periods",
        headers=cycle_user,
        json={"start_date": (date.today() - timedelta(days=10)).isoformat()},
    )
    client.post(
        "/cycle/daily-logs",
        headers=cycle_user,
        json={
            "recorded_on": date.today().isoformat(),
            "symptoms": ["cramps"],
            "energy_level": 4,
            "pain_level": 1,
            "training_readiness": 2,
            "sleep_quality": 2,
            "stress_level": 4,
            "recovery_level": 2,
            "symptom_impact": 1,
        },
    )
    result = client.get("/cycle/recommendations", headers=cycle_user)
    assert result.status_code == 200
    assert result.json()["training_adjustment"] == "adjust"
    assert result.json()["estimated_phase"] is not None
    assert "health_guidance" in result.json()
    assert "performance_guidance" in result.json()


def test_stale_wellbeing_log_is_not_used_for_today_recommendation(client, cycle_user):
    client.put(
        "/cycle/settings",
        headers=cycle_user,
        json={"enabled": True, "average_cycle_length": 28, "average_period_length": 5},
    )
    client.post(
        "/cycle/daily-logs",
        headers=cycle_user,
        json={
            "recorded_on": (date.today() - timedelta(days=4)).isoformat(),
            "energy_level": 1,
            "pain_level": 5,
            "training_readiness": 1,
        },
    )
    result = client.get("/cycle/recommendations", headers=cycle_user)
    assert result.status_code == 200
    assert result.json()["training_adjustment"] == "flexible"
    assert result.json()["based_on"] == []
    assert result.json()["last_reported_on"] == (date.today() - timedelta(days=4)).isoformat()


def test_disabling_cycle_stops_recommendations_and_data_can_be_erased(client, cycle_user):
    client.put(
        "/cycle/settings",
        headers=cycle_user,
        json={"enabled": True, "average_cycle_length": 28, "average_period_length": 5},
    )
    client.post(
        "/cycle/periods",
        headers=cycle_user,
        json={"start_date": (date.today() - timedelta(days=4)).isoformat()},
    )
    client.put(
        "/cycle/settings",
        headers=cycle_user,
        json={"enabled": False, "average_cycle_length": 28, "average_period_length": 5},
    )
    result = client.get("/cycle/recommendations", headers=cycle_user)
    assert result.status_code == 200
    assert result.json()["enabled"] is False
    assert result.json()["training_adjustment"] is None

    erased = client.delete("/cycle/data", headers=cycle_user)
    assert erased.status_code == 204
    assert client.get("/cycle/settings", headers=cycle_user).json() is None
    assert client.get("/cycle/periods", headers=cycle_user).json() == []


def test_estimated_phase_alone_never_changes_training_recommendation(client, cycle_user):
    client.put(
        "/cycle/settings",
        headers=cycle_user,
        json={"enabled": True, "average_cycle_length": 28, "average_period_length": 5},
    )
    client.post(
        "/cycle/periods",
        headers=cycle_user,
        json={"start_date": (date.today() - timedelta(days=10)).isoformat()},
    )

    result = client.get("/cycle/recommendations", headers=cycle_user)
    assert result.status_code == 200
    assert result.json()["estimated_phase"] == "follicular_estimated"
    assert result.json()["training_adjustment"] == "flexible"
    assert result.json()["based_on"] == []

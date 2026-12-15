"""Individual, wellbeing-led training flexibility for female athletes.

Menstrual calendar phase is intentionally not an input to this decision.
This module is coaching support, not diagnosis or medical clearance.
"""


def recommend_cycle_adaptation(
    *,
    energy_level: int | None,
    pain_level: int | None,
    symptoms: list[str] | tuple[str, ...],
    training_readiness: int | None = None,
    sleep_quality: int | None = None,
    stress_level: int | None = None,
    recovery_level: int | None = None,
    symptom_impact: int | None = None,
) -> dict:
    """Return a review suggestion from recent self-reported wellbeing.

    All scales are user-reported 1–5 except pain/symptom impact (0–5).
    No automatic change is made to prescribed workouts or nutrition targets.
    """
    inputs = {
        "energy_level": energy_level,
        "pain_level": pain_level,
        "symptoms": bool(symptoms),
        "training_readiness": training_readiness,
        "sleep_quality": sleep_quality,
        "stress_level": stress_level,
        "recovery_level": recovery_level,
        "symptom_impact": symptom_impact,
    }
    based_on = [key for key, value in inputs.items() if value is not None and value is not False]

    if not based_on:
        return {
            "training_adjustment": "flexible",
            "training_message": (
                "No hay un registro reciente de bienestar. Mantén tu plan si te "
                "sientes bien y ajusta el esfuerzo durante la sesión si lo necesitas."
            ),
            "based_on": [],
        }

    low_markers = sum(
        (
            energy_level is not None and energy_level <= 2,
            training_readiness is not None and training_readiness <= 2,
            sleep_quality is not None and sleep_quality <= 2,
            recovery_level is not None and recovery_level <= 2,
            stress_level is not None and stress_level >= 4,
            pain_level is not None and pain_level >= 3,
        )
    )
    high_impact = (
        (pain_level is not None and pain_level >= 4)
        or (symptom_impact is not None and symptom_impact >= 4)
        or (training_readiness is not None and training_readiness == 1)
        or (energy_level is not None and energy_level == 1)
    )

    if high_impact:
        adjustment = "recovery"
        message = (
            "Prioriza recuperación o descanso; si entrenar se siente cómodo, "
            "elige movimiento suave. No fuerces una sesión con dolor o síntomas intensos."
        )
    elif low_markers >= 2 or (symptom_impact is not None and symptom_impact >= 3):
        adjustment = "adjust"
        message = (
            "Considera reducir carga, volumen o duración, ampliar descansos o "
            "cambiar a una sesión de menor impacto. Reevalúa cómo te sientes."
        )
    elif low_markers == 1 or symptoms:
        adjustment = "flexible"
        message = (
            "No hay motivo para cambiar automáticamente el plan. Usa el "
            "calentamiento y tu esfuerzo percibido para decidir si mantienes "
            "la sesión o haces un ajuste pequeño."
        )
    else:
        adjustment = "maintain"
        message = (
            "Puedes mantener la sesión planificada si te sientes preparada. "
            "Ajusta el esfuerzo durante el entrenamiento según tu respuesta."
        )

    return {
        "training_adjustment": adjustment,
        "training_message": message,
        "based_on": based_on,
    }

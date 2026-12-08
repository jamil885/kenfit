"""Wellbeing-led, non-clinical training suggestions for KenFit Cycle."""

from collections.abc import Sequence


def recommend_cycle_adaptation(
    *,
    energy_level: int | None,
    pain_level: int | None,
    symptoms: Sequence[str],
) -> dict:
    """Suggest flexibility from self-reported wellbeing, never from phase alone.

    The result is guidance only. It does not edit a workout, plan, calories,
    macros, or medical treatment.
    """
    based_on = []
    if energy_level is not None:
        based_on.append("energy_level")
    if pain_level is not None:
        based_on.append("pain_level")
    if symptoms:
        based_on.append("symptoms")

    if not based_on:
        return {
            "training_adjustment": "flexible",
            "training_message": (
                "Aún no hay un registro reciente de bienestar. Sigue tu plan "
                "si te sientes bien o elige una alternativa cómoda."
            ),
            "based_on": [],
        }

    if pain_level is not None and pain_level >= 4 or energy_level == 1:
        adjustment = "recovery"
        message = (
            "Considera descanso o movimiento suave si te resulta cómodo. "
            "No necesitas forzar una sesión."
        )
    elif (
        (pain_level is not None and pain_level >= 3)
        or (energy_level is not None and energy_level <= 2)
        or "fatigue" in symptoms
    ):
        adjustment = "adjust"
        message = (
            "Puedes reducir carga, volumen o duración, ampliar descansos "
            "o elegir una sesión de menor impacto según cómo te sientas."
        )
    else:
        adjustment = "maintain"
        message = (
            "Puedes mantener tu sesión planificada si te sientes preparada. "
            "Ajusta el esfuerzo durante el entrenamiento si lo necesitas."
        )

    return {
        "training_adjustment": adjustment,
        "training_message": message,
        "based_on": based_on,
    }

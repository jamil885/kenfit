"""Evidence-informed education for female athletes across the app's disciplines.

This module provides coaching education, not medical screening, diagnosis,
supplement dosing, pregnancy clearance or an individualized prescription.
"""
from app.models.fitness_profile import FitnessProfile


def build_female_athlete_guidance(discipline: str | None = None) -> dict:
    key = (discipline or "general").strip().lower()

    discipline_focus = {
        "strength": (
            "Programa fuerza con sobrecarga progresiva, técnica y recuperación. "
            "No reduzcas cargas o volumen por ser mujer; individualiza por experiencia y respuesta."
        ),
        "hypertrophy": (
            "Para hipertrofia, controla series efectivas por grupo muscular, proximidad al fallo, "
            "progresión y recuperación. No apliques un volumen menor por sexo ni una cifra fija sin evaluar."
        ),
        "running": (
            "En running, progresa la carga de carrera de forma gradual y registra ritmo, duración, "
            "esfuerzo y recuperación. Vigila fatiga persistente y disponibilidad de energía."
        ),
        "cycling": (
            "En ciclismo, progresa volumen e intensidad según experiencia y calendario deportivo; "
            "vigila alimentación suficiente, hierro cuando existan factores de riesgo y recuperación."
        ),
        "power": (
            "En potencia, prioriza calidad técnica, intención explosiva, descansos suficientes y "
            "progresión conservadora; detén la serie cuando caiga claramente la calidad."
        ),
        "weightlifting": (
            "En halterofilia, la técnica y la calidad de cada repetición mandan. Progresa cargas "
            "según competencia técnica y recuperación, no por fase menstrual estimada."
        ),
        "calisthenics": (
            "En calistenia, progresa por palancas, asistencia, rango, repeticiones y control técnico; "
            "registra por separado trabajo de empuje, tracción, piernas y habilidades."
        ),
        "endurance": (
            "En resistencia, periodiza duración e intensidad según el deporte y controla la carga "
            "interna, la recuperación y la suficiencia de combustible."
        ),
        "conditioning": (
            "En acondicionamiento, combina fuerza y trabajo cardiorrespiratorio sin acumular "
            "intensidad alta todos los días; observa rendimiento y recuperación."
        ),
        "hybrid": (
            "En entrenamiento híbrido, contabiliza la carga total de fuerza y resistencia para "
            "evitar que una modalidad interfiera innecesariamente con la recuperación de la otra."
        ),
        "mobility": (
            "En movilidad, trabaja rangos cómodos y controlados. La movilidad no debe usarse para "
            "forzar articulaciones ni para tratar lesiones sin evaluación."
        ),
    }

    return {
        "title": "Entrenamiento femenino basado en evidencia",
        "discipline": key,
        "discipline_focus": discipline_focus.get(
            key,
            "Programa según objetivo, experiencia, capacidad, preferencias y respuesta individual.",
        ),
        "programming": [
            "Los principios fundamentales de fuerza y acondicionamiento —sobrecarga progresiva, especificidad, técnica y recuperación— también se aplican a las atletas mujeres.",
            "No asumas que una mujer necesita menos carga, menos intensidad o una rutina distinta por defecto. Ajusta por nivel, objetivo, historial, equipo y respuesta real.",
            "Para fuerza, hipertrofia y potencia, utiliza variables respaldadas por la evidencia general y adapta la dosis a la persona; no conviertas promedios de grupo en reglas individuales.",
        ],
        "cycle_and_hormones": [
            "No reduzcas ni aumentes automáticamente el entrenamiento por fase menstrual. La fase estimada por calendario no confirma ovulación ni perfil hormonal.",
            "Registra síntomas, impacto en la sesión, energía, sueño, estrés, recuperación y disposición para entrenar. Ajusta solo cuando la respuesta individual lo justifique.",
            "Anticoncepción hormonal, ciclos irregulares, perimenopausia y menopausia cambian la interpretación del seguimiento; no fuerces una predicción de fases en esos contextos.",
        ],
        "fueling_and_health": [
            "La disponibilidad energética suficiente es prioritaria para salud, adaptación y rendimiento. Evita déficits agresivos o aumentar el gasto sin asegurar una ingesta adecuada.",
            "No uses un umbral universal de disponibilidad energética como diagnóstico: la susceptibilidad individual varía y su medición fuera del laboratorio es difícil.",
            "Sangrado abundante, dietas restrictivas o veganas y alto volumen de entrenamiento pueden aumentar el riesgo de déficit de hierro. La valoración profesional puede incluir hemoglobina, ferritina y saturación de transferrina; KenFit no recomienda dosis de hierro.",
            "La salud ósea requiere atención a la energía disponible, nutrición suficiente y entrenamiento de fuerza apropiado. Dolor óseo, lesión por estrés o alteraciones menstruales persistentes requieren evaluación clínica.",
        ],
        "injury_prevention": [
            "En deportes con saltos, cambios de dirección o aterrizajes, integra fuerza progresiva, control neuromuscular, técnica de aterrizaje y desaceleración.",
            "No etiquetes una fase menstrual como universalmente peligrosa ni sustituyas programas preventivos validados por predicciones del calendario.",
        ],
        "life_stages": [
            "Embarazo y posparto requieren adaptación individual a la etapa, síntomas, antecedentes y valoración profesional; el generador actual de KenFit no debe emitir planes específicos para estas etapas.",
            "Durante perimenopausia y posmenopausia, el entrenamiento de fuerza sigue siendo una herramienta importante para mantener fuerza, masa muscular y salud ósea; la programación debe considerar síntomas, experiencia y recuperación.",
        ],
        "generator_support": {
            "currently_supported": ["strength", "running", "mobility"],
            "catalogued_but_not_auto_generated": [
                "cycling", "calisthenics", "weightlifting", "power",
                "endurance", "conditioning", "hybrid",
            ],
            "notice": (
                "Mostrar orientación para una disciplina no significa que KenFit ya genere "
                "planes especializados para ella. Las disciplinas pendientes necesitan "
                "catálogos, prescripciones, algoritmos y pruebas propios."
            ),
        },
        "notice": (
            "Contenido educativo basado en consensos y posicionamientos científicos. "
            "No diagnostica REDs, tríada de la atleta, anemia, lesiones ni condiciones "
            "ginecológicas; tampoco sustituye a profesionales de medicina y nutrición deportiva."
        ),
    }

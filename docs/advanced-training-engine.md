# KenFit — expansión del motor multideportivo

## Alcance implementado en esta rama

Esta rama agrega una capa pura de programación avanzada (advanced_training.py) y endpoints autenticados en /recommendations. Se conserva el dominio existente de Exercise, Workout, Split y TrainingPlan; esta capa no crea una base de datos paralela.

### 1. Taxonomía de ejercicios
Se incorporó un catálogo técnico inicial con códigos estables, disciplina, patrón de movimiento, músculos primarios y secundarios. El volumen atribuye 1 serie efectiva al músculo primario y 0.5 al secundario. La taxonomía es una estimación de programación y debe revisarse con entrenadores antes de convertirla en un catálogo comercial exhaustivo.

### 2. Volumen semanal por grupo muscular
weekly_muscle_volume suma series por grupo muscular y excluye series con RPE inferior a 6. volume_status compara contra referencias configurables por objetivo, sin convertir 10 series en una obligación ni en un umbral clínico. El endpoint /recommendations/weekly-volume recibe las sesiones de la semana y devuelve volumen e interpretación.

### 3. Periodización semanal
periodize produce bloques de acumulación, construcción, intensificación y descarga, con multiplicadores conservadores de volumen y objetivos de RPE. La descarga se ofrece como plantilla operativa, no como regla universal: la literatura no demuestra que una periodización compleja sea necesaria para todos los adultos sanos.

### 4. Ciclismo
El generador ofrece sesiones de base aeróbica, tempo, umbral, VO2 y sprint, con calentamiento, bloque principal, recuperación y vuelta a la calma. Usa RPE y prueba del habla; no inventa zonas FTP sin una prueba válida.

### 5. Calistenia y halterofilia
Calistenia usa regresiones y progresiones de palanca/ángulo, repeticiones y control. Halterofilia prioriza técnica, RPE moderado y detener la serie si se deteriora la velocidad o posición; no programa intentos máximos no supervisados.

### 6. Potencia y acondicionamiento
Potencia se programa con pocas repeticiones, descansos amplios y reglas de parada por pérdida de calidad. Acondicionamiento utiliza intervalos y estaciones con límites de intensidad y recuperación.

### 7. Híbrido
hybrid_week alterna fuerza de tren inferior, aeróbico fácil, fuerza de tren superior y resistencia de calidad para gestionar interferencia y evitar acumular días duros consecutivos.

### 8. Seguimiento del rendimiento
performance_metrics resume carga interna descriptiva (duración × RPE de sesión), tendencia y mejores registros de distancia, tiempo, potencia, ritmo, carga y repeticiones. No utiliza ACWR como predictor de lesión ni interpreta una tendencia aislada como diagnóstico.

### 9. Etapas de vida
life_stage_guidance añade guías independientes para embarazo, posparto y menopausia/perimenopausia. No ofrece autorización médica, diagnóstico, retorno automático al running ni progresiones clínicas. Los síntomas, antecedentes y complicaciones requieren derivación a profesionales cualificados.

## Endpoints

- POST /recommendations/training-blueprint: blueprint por disciplina y semanas.
- POST /recommendations/weekly-volume: cálculo de volumen a partir de sesiones aportadas.
- POST /recommendations/performance-summary: resumen de métricas aportadas.
- GET /recommendations/weekly-volume/history: volumen de las series registradas en los últimos 7 días (solo cuenta ejercicios reconocidos y series con RPE >= 6).
- GET /recommendations/performance-summary/history: tendencias calculadas desde el historial persistido del usuario.
- GET /recommendations/exercise-taxonomy: catálogo de códigos, patrones y músculos usados por el motor.
- POST /recommendations/life-stage-guidance: orientación por etapa de vida.

Todos requieren autenticación. Los endpoints de blueprint devuelven estructuras calculadas y todavía no convierten automáticamente todos los blueprints en entidades persistidas de TrainingPlan/Workout. El historial de sesión sí amplía su persistencia con RPE de sesión, distancia, frecuencia cardiaca, potencia, cadencia y desnivel mediante una migración Alembic. La sincronización con Apple Health, Garmin o ciclocomputadores requiere completar integraciones externas y el flujo móvil.

## Evidencia y jerarquía de fuentes

1. ACSM Position Stand 2026, umbrella review de 137 revisiones sistemáticas y más de 30,000 participantes. Informa los principios generales de fuerza, hipertrofia y potencia. PMID 41843416; DOI 10.1249/MSS.0000000000003897.
2. IOC Consensus: Optimizing Performance of the Elite Athlete (2025). Advierte que las apps de calendario menstrual no son una base válida para prescribir entrenamiento por fase; recomienda individualizar según síntomas y mediciones válidas.
3. Female Athlete Triad Coalition Consensus Update 2025, Parts 1 and 2. Sustenta la atención a disponibilidad energética, función reproductiva, salud ósea y evaluación multidisciplinaria.
4. ACOG Committee Opinion No. 650 sobre actividad física durante embarazo y posparto. Es una referencia clínica de obstetricia; KenFit no sustituye evaluación individual.

## Limitaciones explícitas

- El catálogo técnico es una primera versión; no es una biblioteca exhaustiva ni reemplaza revisión biomecánica.
- La atribución de series indirectas a músculos secundarios (0.5) es una convención transparente, no una medición fisiológica exacta.
- Los blueprints especializados son plantillas iniciales y requieren adaptación por pruebas, calendario competitivo, equipamiento, historial y experiencia.
- Los módulos de embarazo/posparto/menopausia son educativos y de seguridad, no algoritmos clínicos.
- No se ha afirmado validación clínica ni rendimiento competitivo superior.

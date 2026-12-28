# KenFit — auditoría inicial de calidad del producto

Fecha: 2026-12-28
Rama de trabajo: `fix/kenfit-user-feedback-training-ux`
Base inspeccionada: `main` (`d47a269004a19a8e4573d7d635521e8b908f94dd`)

## Alcance

Auditoría inicial del código disponible en `main` frente al feedback recibido de usuarios y la especificación funcional de KenFit. Esta revisión no consulta ni modifica la base de datos de producción. Los conteos del catálogo se refieren exclusivamente a definiciones versionadas en el repositorio.

## Hallazgos

| Área | Estado observado en `main` | Trabajo requerido |
|---|---|---|
| Identidad visual | La pantalla de autenticación usa un icono genérico de hoja. `mobile/app.json` no declara recursos propios de icono ni splash. | Crear identidad de marca y conectar assets reales a Expo. |
| Fecha de nacimiento | El perfil usa un campo de texto con formato `AAAA-MM-DD` y validación manual. | Reemplazar por selector de fecha accesible y conservar validación de fecha real/no futura. |
| Objetivos múltiples | El modelo y API almacenan un solo campo `goal`; el perfil presenta selección única. | Mantener `goal` como objetivo principal por compatibilidad y añadir hasta dos objetivos secundarios con validación. |
| Catálogo en español | Los ejercicios de sistema se definen principalmente con nombres e instrucciones en inglés. La app muestra `exercise.name` e `instructions` directamente. | Añadir localización estructurada sin reemplazar identificadores ni nombres originales. |
| Descripciones y técnica | El modelo admite `description` e `instructions`; la pantalla Workout muestra las instrucciones si existen. | Completar fichas técnicas, mejorar presentación y detectar registros sin instrucciones. |
| Gimnasio y máquinas | El modelo admite equipamiento como `machine` y `cable`, pero el perfil solo ofrece peso corporal, mancuernas, barra y bandas. La cobertura de máquinas del catálogo es limitada. | Ampliar opciones de equipamiento y ejercicios de máquinas; comprobar filtros del generador. |
| Splits | Existe entidad Split flexible y el seed incluye una plantilla Full Body de 3 días. El generador tiene reglas por disciplina/frecuencia, pero no se ha confirmado una biblioteca completa de splits visibles al usuario. | Auditar recomendaciones y explicar por qué se selecciona cada estructura. |
| Temporizadores | Workout contiene cronómetro de sesión y cuenta regresiva de descanso. No se observa cuenta regresiva dedicada para bloques de duración/resistencia; el descanso no se limpia al llegar a cero. | Corregir estado del descanso, añadir timer de intervalos/duración y mejorar controles/estados. |
| Catálogo | El código de `main` define 49 ejercicios en el catálogo avanzado y 7 ejercicios en el seed inicial; hay 4 nombres repetidos, por lo que son 52 nombres únicos definidos en código. | Expandir con cobertura útil, taxonomía y contenido de ejecución. No confundir este número con el total en producción o ejercicios creados por usuarios. |

## Riesgo de integración

Hay dos PR abiertos relacionados con el motor de entrenamiento:

- PR #8: `feature/training-engine-evidence-v2` hacia `main`.
- PR #9: `feature/advanced-multisport-training-engine` hacia `feature/training-engine-evidence-v2`.

El PR #9 está apilado sobre el PR #8. Ambos deben revisarse y validarse antes de integrar; esta rama de correcciones parte de `main` y no asume que esos cambios ya estén disponibles.

## Orden de ejecución propuesto

1. Registro/perfil: objetivos principal + hasta dos secundarios, manteniendo compatibilidad con `goal`.
2. UX de fecha de nacimiento y assets de marca.
3. Localización del catálogo y fichas de ejercicios.
4. Equipamiento de gimnasio y cobertura de máquinas.
5. Splits: inventario real, criterios de recomendación y explicación al usuario.
6. Temporizadores: descanso, duración e intervalos.
7. Pruebas de regresión, migraciones y revisión de integración de PR #8/#9.

## Criterios de seguridad de datos

- No renombrar ejercicios ni cambiar IDs usados por rutinas e historial.
- Mantener el objetivo principal existente para no romper generadores ni clientes antiguos.
- Añadir columnas de forma compatible y con valores por defecto para perfiles existentes.
- No ejecutar migraciones ni despliegues contra producción desde esta auditoría.

## Implementación en PR #17 (en revisión)

- **Objetivos:** un objetivo principal y hasta dos secundarios, persistidos y validados. Los secundarios ya influyen en la prescripción: fuerza ajusta el énfasis de los compuestos; hipertrofia aumenta de forma limitada el volumen accesorio; resistencia o pérdida de grasa añade un bloque aeróbico suave de 5–10 minutos. Los objetivos secundarios todavía no recalculan macros ni calorías.
- **Fecha de nacimiento:** selector de calendario en español, con fechas futuras deshabilitadas y acceso a los pasos completos al editar el perfil.
- **Identidad visual:** isotipo vectorial en mobile/assets/kenfit-logo.svg, icono de app, foreground adaptativo de Android y recurso de splash conectados a mobile/app.json.
- **Localización:** nombres e instrucciones de ejecución traducidos en la interfaz española para el catálogo integrado. Las claves, IDs y nombres originales del backend se conservan; ejercicios personalizados o sin traducción muestran el texto original.
- **Catálogo:** advanced_training.EXERCISE_CATALOG define ahora 83 entradas. Se añadieron ejercicios de barra y mancuernas, bandas, calistenia, running, movilidad, resistencia y bloques híbridos. La taxonomía de volumen muscular también reconoce los nuevos nombres.
- **Gimnasio:** opción explícita gym_only; la selección de fuerza/hipertrofia se limita a máquinas, poleas y pesos libres de gimnasio, sin recurrir a ejercicios sin equipamiento. El catálogo incluye quince ejercicios de máquinas/poleas.
- **Seeder:** python -m app.seed_gym_catalog carga de forma idempotente los ejercicios de máquinas/poleas y los nuevos ejercicios multideporte después de las migraciones. No se insertan filas de catálogo desde Alembic para no interferir con la conversión PC heredada.
- **Splits de fuerza/hipertrofia:** Full Body (1–3 días); Upper/Lower (4 días); Upper/Lower + Full Body (5 días para perfiles no avanzados); Bro Split (5 días, avanzados con objetivo de hipertrofia); PPL (6 días); Arnold Split (6 días, avanzados con objetivo de hipertrofia). La generación automática rechaza más de cuatro días de fuerza para principiantes. Los splits se construyen por patrones de movimiento y no solo por etiqueta.
- **Otras disciplinas:** running distribuye carrera suave, tempo, carrera larga e intervalos según experiencia; ciclismo conserva bloques de calentamiento, base, tempo, intervalos y recuperación; híbrido combina fuerza, aeróbico, movilidad y acondicionamiento en una misma sesión.
- **Temporizadores:** cronómetro de sesión, descanso y duración usan marcas de tiempo guardadas en SecureStore. Se restauran al volver a la pantalla o a primer plano; no dependen de que JavaScript mantenga un intervalo activo en segundo plano.
- **Límites restantes:** la selección manual de split aún no está expuesta en la interfaz móvil (la app usa el modo automático); no se envían notificaciones del sistema cuando vence un temporizador en segundo plano; la localización no sustituye textos personalizados ni crea todavía un sistema multilingüe completo.

## Validación de CI

En el commit de código validado antes de esta actualización documental, los tres trabajos de CI pasaron:

- PostgreSQL: 107 pruebas aprobadas.
- SQLite: 103 pruebas aprobadas y 4 omitidas por requerir PostgreSQL.
- Móvil: 14 pruebas aprobadas; TypeScript, Prettier y exportación web correctos.
- Ruff: sin errores.
- Migraciones Alembic: validación completada en SQLite y PostgreSQL.

No se ha desplegado ni migrado producción. El seeder de catálogo debe ejecutarse como tarea controlada después de aplicar migraciones en el entorno destino.

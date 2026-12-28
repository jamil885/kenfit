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

- Objetivos: un principal y hasta dos secundarios, persistidos y validados. Los secundarios aún no modifican automáticamente el plan ni la nutrición.
- Fecha de nacimiento: selector de calendario en español, con fechas futuras deshabilitadas.
- Catálogo: nombres de los ejercicios de sistema traducidos en la interfaz española; los nombres originales y las claves del backend se conservan. Los ejercicios personalizados no traducidos muestran su nombre original.
- Gimnasio: opción explícita `gym_only`; el generador de fuerza/hipertrofia selecciona el catálogo de quince ejercicios de máquinas y poleas y la migración añade esos ejercicios al catálogo con grupos musculares.
- Temporizadores: se conserva el cronómetro de sesión, se corrige el final del contador de descanso y se añade cuenta regresiva para prescripciones por duración.
- Splits: la generación automática de fuerza/hipertrofia sigue limitada a Full Body de 1–3 días. La app explica que Upper/Lower, PPL, Arnold y Bro Split todavía no se generan automáticamente. No se presentan como soportados hasta implementar y probar su lógica real.

## Validación de CI

En el último commit revisado, los tres trabajos de CI pasaron:
- PostgreSQL: 101 pruebas aprobadas.
- SQLite: 97 pruebas aprobadas y 4 omitidas por requerir PostgreSQL.
- Móvil: 14 pruebas aprobadas, TypeScript y Prettier correctos, y exportación web completada.
- Ruff: sin errores.

No se ha desplegado ni migrado producción. El seeder de gimnasio todavía debe ejecutarse como tarea controlada después de aplicar migraciones en el entorno destino.

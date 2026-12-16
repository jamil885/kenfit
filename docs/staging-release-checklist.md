# KenFit — checklist de staging y liberación

Este procedimiento aplica a `integration/consolidated-kenfit` y a la PR #10. **No ejecutar contra producción durante la fase de staging.**

## Estado de infraestructura detectado

- Proyecto Neon localizado: `kenfit-beta` (`plain-lake-01314376`).
- Única rama visible: `production` (`br-silent-meadow-b878yzh4`).
- Estado reportado por Neon: `archived`.
- No hay una rama Neon separada llamada `staging` disponible en el proyecto.
- Por seguridad, no se ha despertado el compute, creado otra rama, ejecutado migraciones ni cambiado datos.

## 1. Preparar staging

- [ ] Crear/activar una rama Neon de staging aislada de producción y confirmar el presupuesto/cómputo.
- [ ] Configurar Render staging para usar la conexión pooled de esa rama en runtime.
- [ ] Configurar Alembic para usar conexión directa (sin `-pooler`) al ejecutar migraciones.
- [ ] Confirmar que el backend de staging no apunta a la base de producción.
- [ ] Registrar versión desplegada, SHA y fecha.

## 2. Migraciones

Las migraciones nuevas del PR son:

1. `d4a9c21e7b30_add_athlete_wellbeing_fields.py`
2. `e6f8c2a91d40_add_advanced_performance_metrics.py` (incluye distancia y cadencia media multideportiva)
3. `e4f1b9c2a7d3_nutrition_catalog.py`
4. `81025b299a1e_allow_incomplete_food_nutrition_data.py`
5. `a4b6c8d0e2f1_add_food_portions_and_localization.py`

En staging, después de backup/snapshot:

```bash
cd backend
alembic current
alembic upgrade head
alembic current
```

El resultado esperado es `a4b6c8d0e2f1` como única revisión final.

Verificar presencia y nulabilidad de:
- `cycle_daily_logs.training_readiness`
- `cycle_daily_logs.sleep_quality`
- `cycle_daily_logs.stress_level`
- `cycle_daily_logs.recovery_level`
- `cycle_daily_logs.symptom_impact`
- `workout_logs.session_rpe`
- `workout_logs.average_heart_rate_bpm`
- `workout_logs.max_heart_rate_bpm`
- `workout_logs.average_power_w`
- `workout_logs.normalized_power_w`
- `workout_logs.distance_meters`
- `workout_logs.average_cadence_rpm`
- `workout_logs.elevation_gain_m`

Todos los campos nuevos son opcionales para preservar los registros históricos.

## 3. Catálogo y API smoke tests

- [ ] Ejecutar `python -m app.seed` dos veces y confirmar que no duplica ejercicios ni relaciones musculares.
- [ ] Confirmar que el catálogo de sistema se puede consultar sin exponer ejercicios privados de otros usuarios.
- [ ] Generar un plan de cada disciplina: strength, hypertrophy, running, cycling, calisthenics, weightlifting, power, conditioning, hybrid y mobility.
- [ ] Confirmar que cada semana tiene sus propios días/sesiones y fases esperadas.
- [ ] Consultar `GET /training-plans/{id}/weekly-volume?week=1` y validar conteos con un plan conocido.
- [ ] Registrar un entrenamiento con métricas vacías y otro con RPE/FC/potencia/cadencia/desnivel.
- [ ] Consultar `GET /progress/performance?days=90` y comprobar aislamiento por usuario.
- [ ] Probar `GET /recommendations/life-stage` para cada etapa y validar que parámetros incompatibles devuelven 422.
- [ ] Verificar que las recomendaciones de ciclo usan bienestar/síntomas reportados y no prescriben por fase estimada.

## 4. Pruebas funcionales móviles

- [ ] Instalar un APK de staging nuevo, distinto del APK anterior.
- [ ] Crear usuario de prueba y completar perfil.
- [ ] Generar y abrir planes de varias disciplinas.
- [ ] Revisar volumen semanal por grupo muscular.
- [ ] Registrar una sesión y revisar historial/rendimiento.
- [ ] Verificar pantallas de ciclo y etapa de vida.
- [ ] Probar red intermitente, sesión expirada, estados vacíos y errores 4xx/5xx.
- [ ] Confirmar que los textos educativos no se presentan como diagnóstico ni autorización clínica.

## 5. Criterios de aprobación

El PR puede pasar a revisión final cuando:
- [ ] CI completo en el SHA exacto del PR está verde.
- [ ] Migraciones aplican desde el head de `main` en una rama staging limpia.
- [ ] Seed repetido es idempotente.
- [ ] Todos los endpoints nuevos están cubiertos por pruebas de autorización, validación y aislamiento de usuario.
- [ ] Smoke tests backend y móvil completados.
- [ ] Un entrenador certificado revisa catálogo, progresiones y prescripciones.
- [ ] Profesionales cualificados revisan el contenido de embarazo/posparto/menopausia.
- [ ] Se revisa el plan de rollback y se confirma backup/snapshot.

## 6. Liberación

1. Aprobación humana de la PR #10.
2. Merge a `main`.
3. Despliegue backend controlado y migración de producción en ventana acordada.
4. Verificación de `/health`, `/health/database`, autenticación y endpoints nuevos.
5. Generar APK de producción solo después de confirmar que backend y DB están compatibles.
6. Beta cerrada con monitoreo de errores y feedback antes de publicación amplia.

**Regla de seguridad:** no aplicar migraciones en producción ni desplegar el APK de producción mientras falte cualquiera de las aprobaciones anteriores.

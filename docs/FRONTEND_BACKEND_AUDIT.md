# Auditoría de cobertura frontend-backend KenFit

**Referencia:** `main` en `3d1218e129f27b5cc19c497cec46bb05d25135a7`, más la ampliación de frontend propuesta en PR #12.  
**Alcance:** aplicación Expo/React Native `mobile/` frente a routers FastAPI y especificación funcional.

## Resultado de la segunda fase

La primera fase incorporó entrenamiento avanzado, blueprints, sesiones y paleta de Cycle. Esta segunda fase expone operaciones CRUD que ya existían en el backend y que no estaban disponibles en la aplicación.

| Dominio | Cobertura actual de interfaz | Operaciones expuestas |
|---|---|---|
| Ejercicios | Biblioteca de ejercicios | Listar, crear, editar, duplicar y eliminar. La API valida propiedad; los elementos globales se pueden duplicar, no editar ni borrar. |
| Splits | Gestor de estructura | Crear, editar, duplicar y archivar. Los días se editan como JSON con validación del backend. |
| Planes | Gestor de estructura | Crear, editar, duplicar y archivar. Calendario semanal se edita como JSON y usa IDs de workouts existentes. |
| Alimentos propios | Biblioteca de alimentos | Listar y editar con GET/PUT. Los alimentos compartidos no se presentan como editables. |
| KenFit Cycle | Historial de periodos y bienestar | Editar/eliminar periodos; editar/eliminar registros diarios; borrar todos los datos sigue requiriendo confirmación. |
| Workouts | Pantallas existentes | Crear, consultar, ejecutar y duplicar; edición/archivado completo sigue pendiente. |
| Nutrición | Pantallas existentes | Buscar alimentos, registrar comidas, metas, resumen y edición de alimentos propios. La edición de comidas registradas no está expuesta. |

## Contratos de backend utilizados

- Ejercicios: `GET/POST /exercises`, `GET/PATCH/DELETE /exercises/{id}`, `POST /exercises/{id}/duplicate`.
- Splits: `GET/POST /splits`, `GET/PUT/DELETE /splits/{id}`, `POST /splits/{id}/duplicate`.
- Planes: `GET/POST /training-plans`, `GET/PUT/DELETE /training-plans/{id}`, `POST /training-plans/{id}/duplicate`.
- Alimentos: `GET /nutrition/foods`, `GET/PUT /nutrition/foods/{id}`.
- Cycle: `PATCH/DELETE /cycle/periods/{id}` y `PATCH/DELETE /cycle/daily-logs/{id}`.

La autorización no se simula en el cliente: la API autenticada aplica la propiedad de cada recurso. La interfaz deshabilita acciones de edición para contenido global y permite duplicarlo a la biblioteca propia.

## Limitaciones y riesgos

- El gestor de splits y planes utiliza campos JSON para los días y el calendario. Es funcional para el MVP, pero no es la experiencia visual final de un constructor por arrastrar y soltar. Requiere validar los IDs de workouts y los límites de semanas/días.
- La pantalla de ejercicios permite modificar los campos generales y conserva la relación de grupos musculares existente; todavía no incorpora un editor visual de asignación de grupos musculares.
- La edición de alimentos solo se ofrece para alimentos propios; no modifica el catálogo de referencia.
- El historial Cycle contiene información personal sensible. No se envía a analítica externa; las acciones destructivas requieren confirmación.
- No se aplicaron cambios al backend, migraciones ni base de datos. No se ejecutaron cambios de datos en producción.
- La fase no incluye todavía edición/archivado de workouts ni edición de comidas ya registradas.

## Validación

PR #12 ejecuta el workflow `.github/workflows/backend-tests.yml`: TypeScript, pruebas móviles, formato, export web, pytest SQLite/PostgreSQL y migraciones. La validación debe considerarse pendiente hasta que todos los jobs del HEAD más reciente terminen en verde. No desplegar Render ni generar APK automáticamente al integrar este PR.

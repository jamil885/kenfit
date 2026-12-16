# Auditoría de cobertura frontend-backend KenFit

**Referencia auditada:** `main` en el commit `e5e4605e66a346dc8bdf13ffef5cbaee57d027f9`.  
**Alcance:** aplicación Expo/React Native en `mobile/` comparada con routers FastAPI de `backend/app/api/routes/` y con la especificación funcional del sistema de entrenamiento.

## Resumen ejecutivo

El frontend existente ya implementaba los flujos principales de usuario: autenticación, perfil fitness, entrenamiento basado en workouts, registro de resultados, progreso, nutrición y KenFit Cycle. Sin embargo, el backend consolidado expone capacidades que no tenían una interfaz móvil correspondiente. La brecha principal estaba en el motor multideportivo, taxonomía, analítica de volumen muscular e historial avanzado de rendimiento. También existía una API de ciclo de vida de sesiones (`/training-sessions`) sin interfaz.

Esta rama incorpora una primera ampliación de cobertura: pantalla de entrenamiento avanzado, consumo de blueprints, taxonomía, análisis histórico de carga y rendimiento, ciclo de vida de sesiones y una paleta visual propia para KenFit Cycle.

## Matriz de cobertura

| Dominio / endpoints | Estado antes de esta rama | Estado en esta rama | Observaciones |
|---|---|---|---|
| `/auth/register`, `/auth/login`, `/auth/me`, recuperación y eliminación | Cubierto | Cubierto | Flujos de autenticación, recuperación y eliminación ya presentes. Revisar logout remoto como mejora. |
| `/fitness-profile` GET/POST/PATCH/PUT | Cubierto | Cubierto | Perfil y preferencias se administran desde Session/Profile. |
| `/exercises` GET/POST/GET detail | Parcial | Parcial | Catálogo y creación usados; edición, duplicación y borrado no tienen flujos completos. |
| `/exercises/disciplines`, `/exercises/muscle-groups` | Sin integración visible | Pendiente | El frontend usa etiquetas y catálogos locales en varios formularios. |
| `/workouts` GET/POST/detail/duplicate | Mayormente cubierto | Mayormente cubierto | Crear, consultar, ejecutar y duplicar están disponibles. La edición y el archivado deben completarse. |
| `/splits` CRUD/duplicate | Parcial | Parcial | Se consultan y visualizan; no existe editor completo para crear/editar/duplicar/archivar splits. |
| `/training-plans` CRUD/duplicate/weekly-volume | Parcial | Parcial | Listado, detalle, generación y volumen de plan se consumen; editor CRUD manual pendiente. |
| `/training-sessions` lifecycle | Sin interfaz | Integrado | La pantalla avanzada permite iniciar, completar y cancelar sesiones; usa el enum real `IN_PROGRESS`. |
| `/workout-logs` y `/progress/*` | Cubierto | Cubierto | Registro, detalle, historial, peso, resumen y rendimiento de 90 días ya estaban conectados. |
| `/recommendations/training-plan`, `/progression`, `/female-athlete`, `/life-stage` | Cubierto | Cubierto | Generación básica, sugerencias, guía de atleta y guía por etapa de vida presentes. |
| `/recommendations/training-blueprint` | Sin interfaz | Integrado | Nueva pantalla genera y presenta periodización por disciplina compatible con el contrato. |
| `/recommendations/exercise-taxonomy` | Sin interfaz | Integrado | Se presenta el catálogo relevante para la disciplina elegida. |
| `/recommendations/weekly-volume/history` | Sin interfaz | Integrado | Nueva visualización de volumen muscular de los últimos siete días. |
| `/recommendations/performance-summary/history` | Sin interfaz | Integrado | Nueva visualización de carga y tendencia histórica. |
| `/recommendations/weekly-volume`, `/performance-summary` POST | Sin interfaz directa | Pendiente / no prioritario | Son endpoints de cálculo con sesiones suministradas; la interfaz prioriza los endpoints históricos basados en datos persistidos. |
| `/recommendations/life-stage-guidance` POST | Sin interfaz directa | Pendiente | Existe guía GET por etapa de vida ya integrada; endpoint POST alternativo requiere definir un flujo de disciplina/etapa. |
| `/nutrition/foods`, portions, meals, summary, targets, estimate | Mayormente cubierto | Mayormente cubierto | Búsqueda, porciones, registro, resumen y metas disponibles. Falta revisar actualización de alimentos y filtros avanzados. |
| `/nutrition/foods/{id}` PUT | Sin interfaz de edición visible | Pendiente | La creación de alimentos propios existe; edición de alimento no está expuesta en la UI. |
| `/cycle` settings, overview, recommendations, periods, daily-logs, data deletion | Parcialmente cubierto | Parcialmente cubierto | Configuración, overview, recomendaciones, creación/edición del registro diario y borrado total disponibles. Edición/borrado de periodos e historial de logs necesita UI adicional. |

## Cambios realizados en esta rama

1. Nueva pantalla `mobile/src/screens/AdvancedTraining.tsx`:
   - Genera blueprint para ciclismo, calistenia, halterofilia, potencia, acondicionamiento e híbrido.
   - Muestra fases, RPE orientativo, multiplicadores y notas de progresión.
   - Consulta taxonomía de ejercicios.
   - Consulta volumen muscular histórico.
   - Consulta rendimiento histórico.
   - Permite iniciar, completar y cancelar sesiones mediante `/training-sessions`.
2. Navegación: nueva ruta `AdvancedTraining` y acceso desde Entreno.
3. KenFit Cycle: acceso visible para perfiles femeninos desde Entreno.
4. Nueva paleta Cycle en tonos ciruela, rosa empolvado y lavanda, aplicada solo a la pantalla Cycle y su encabezado. La paleta principal de KenFit no cambia.
5. La participación en Cycle sigue siendo opcional; entrar a la pantalla no activa el seguimiento automáticamente.

## Limitaciones y decisiones pendientes

- Los blueprints de `/training-blueprint` son estructuras orientativas devueltas por el motor; no son planes persistidos. La pantalla lo comunica explícitamente.
- El endpoint de volumen usa créditos heurísticos de series (primario = 1, secundario = 0.5) y el motor excluye esfuerzos por debajo del umbral documentado. No debe presentarse como medición fisiológica ni como predicción de lesión.
- Las recomendaciones de ciclo y etapas de vida son informativas, no diagnósticas ni autorización clínica.
- La siguiente iteración de paridad debe completar el CRUD de splits/planes/ejercicios, la edición de alimentos y el historial editable de periodos/logs de Cycle.
- Esta rama no modifica el backend, no aplica migraciones y no despliega Render.

## Validación

La rama debe pasar el workflow `.github/workflows/backend-tests.yml`, especialmente `npm run typecheck`, `npm test`, `npm run format:check` y `npm run export:web`. No declarar validación completa hasta que GitHub Actions termine en verde para el HEAD del PR.

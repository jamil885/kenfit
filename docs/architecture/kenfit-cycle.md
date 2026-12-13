# KenFit Cycle — diseño técnico y alcance inicial

## Objetivo

Añadir un módulo opcional para que una usuaria pueda registrar información de su ciclo menstrual y su bienestar, y recibir sugerencias flexibles de entrenamiento y orientación general de nutrición sin perder de vista su objetivo físico.

KenFit Cycle no es una aplicación separada, no es obligatorio para utilizar KenFit y no sustituye atención médica.

## Decisiones de producto

- La función estará desactivada por defecto y solo se activará mediante consentimiento explícito.
- No se inferirá ni modificará el género del perfil para habilitarla. La elegibilidad se determina por la decisión voluntaria de la persona, no por el campo `gender`.
- La usuaria podrá pausar el seguimiento y eliminar por separado su configuración y todos sus registros.
- No se solicitarán datos de fertilidad, actividad sexual, embarazo, anticoncepción ni diagnósticos en la primera versión.
- No habrá notificaciones relacionadas con el ciclo activadas por defecto.
- Los datos del ciclo no se usarán para publicidad, analítica de marketing ni entrenamiento de modelos.
- Los endpoints serán autenticados y limitarán cada consulta al usuario actual. No habrá acceso administrativo ordinario a estos registros.
- La interfaz no mostrará información menstrual en notificaciones del sistema ni en pantallas compartidas.
- El módulo no cambiará automáticamente un plan existente ni eliminará entrenamientos programados.

## Alcance MVP

### Configuración opcional
- Activar/desactivar KenFit Cycle.
- Duración habitual del ciclo (rango validado configurable).
- Duración habitual del sangrado.
- Fecha de inicio del último periodo, si la usuaria desea registrarla.
- Estado de seguimiento: activo, pausado o no configurado.

### Registro
- Registrar inicio y fin del periodo.
- Registrar síntomas desde una lista controlada y ampliable.
- Registrar energía percibida y molestias/dolor con escalas simples.
- Editar y eliminar registros.
- No incluir notas libres en la primera versión para reducir la captura accidental de información sensible.

### Estimación
- Calcular únicamente una ventana/fase estimada a partir de fechas declaradas y duración habitual.
- Mostrar claramente que es una estimación, no una medición hormonal ni un diagnóstico.
- Si faltan datos, hay ciclos variables o la estimación no es fiable, mostrar “sin estimación suficiente”.
- No asumir un ciclo de 28 días como universal.
- Permitir que la usuaria corrija las fechas y que las predicciones se recalculen.

### Recomendaciones de entrenamiento
- Mantener el objetivo, la disciplina y el plan actuales como referencia.
- Priorizar cómo la usuaria reporta sentirse (energía, dolor, síntomas) frente a una regla fija por fase.
- Ofrecer alternativas opcionales: mantener sesión, reducir volumen/intensidad, sustituir ejercicios por variantes cómodas o elegir recuperación.
- Nunca imponer descanso ni aumentar la carga por estar en una fase concreta.
- La usuaria confirma cualquier ajuste. El plan y el historial original permanecen intactos.
- Las recomendaciones iniciales serán reglas transparentes y conservadoras, no un modelo de IA.

### Nutrición
- En el MVP se mostrarán contenidos educativos generales y recordatorios neutrales de hábitos.
- No cambiar calorías ni macros automáticamente por fase menstrual.
- No recomendar suplementos, dietas terapéuticas ni tratamientos de síntomas.
- La usuaria conserva el control de sus metas nutricionales.

## Arquitectura prevista

Mantener el patrón actual del backend (SQLAlchemy models, Pydantic schemas, rutas FastAPI, servicios y migraciones Alembic).

Entidades sugeridas:
- `CycleSettings`: configuración por usuario, consentimiento/activación y duraciones habituales.
- `CyclePeriod`: intervalos de periodo registrados por la usuaria.
- `CycleDailyLog`: fecha, síntomas seleccionados, energía y nivel de molestias.

Servicios sugeridos:
- `cycle_tracking`: configuración, validación, CRUD y aislamiento por propietario.
- `cycle_estimation`: cálculo determinista de estimaciones y grado de confianza.
- `cycle_recommendations`: sugerencias no clínicas basadas primero en bienestar reportado.

Rutas sugeridas bajo `/cycle`:
- `GET /cycle/settings`
- `PUT /cycle/settings`
- `GET /cycle/overview`
- `GET /cycle/periods`
- `POST /cycle/periods`
- `PATCH /cycle/periods/{period_id}`
- `DELETE /cycle/periods/{period_id}`
- `GET /cycle/daily-logs`
- `POST /cycle/daily-logs`
- `DELETE /cycle/daily-logs/{log_id}`
- `DELETE /cycle/data` para eliminación completa, con confirmación explícita en la app.

Las rutas de lectura/escritura deben utilizar `get_current_user` y filtrar todas las operaciones por `current_user.id`. La eliminación completa se ejecutará en una transacción y eliminará también la configuración.

## Integración móvil prevista

- Añadir una pestaña/pantalla KenFit Cycle visible como opción general, con onboarding explicativo.
- Mostrar activación voluntaria, privacidad, calendario, registros y recomendaciones.
- Si está desactivado, ofrecer una tarjeta discreta para conocer la función, sin pedir datos del ciclo.
- Añadir tipos y funciones al cliente API centralizado.
- No guardar síntomas o fechas del ciclo en almacenamiento local persistente adicional.
- Limpiar caché de consultas al cerrar sesión y al desactivar/eliminar el módulo.
- No añadir datos del ciclo a la demostración pública con información ficticia que pueda confundirse con datos reales.

## Seguridad y privacidad

- Tratar los datos como información de salud sensible.
- Consentimiento explícito y revocable; minimización de datos.
- Aislamiento estricto por usuario en backend y pruebas cruzadas de acceso.
- No incluir datos sensibles en logs, mensajes de error, analítica ni notificaciones.
- Añadir pruebas de autorización, validación, edición, eliminación y cascada.
- La desactivación pausa el procesamiento; la eliminación borra todos los registros del módulo.
- Documentar retención, exportación y eliminación en la política de privacidad antes de publicar.

## Pruebas de aceptación

1. Una cuenta sin activar KenFit Cycle utiliza el resto de la app sin cambios.
2. Activar el módulo requiere una acción afirmativa y muestra el aviso de privacidad.
3. Una usuaria puede registrar, editar y borrar sus periodos y registros diarios.
4. Un usuario distinto no puede consultar, editar ni borrar los registros ajenos (404/403 sin filtrar existencia).
5. Desactivar el módulo detiene las recomendaciones y no altera el plan de entrenamiento.
6. Eliminar datos elimina configuración, periodos y registros diarios.
7. Las estimaciones manejan correctamente cambios de mes/año, años bisiestos, ciclos variables y datos insuficientes.
8. Ninguna fase genera automáticamente cambios de carga, calorías o macros.
9. La app limpia los datos en caché al cerrar sesión.
10. Backend: suite de pruebas, Ruff, Alembic y validación PostgreSQL. Móvil: typecheck, tests, formato y flujo E2E.

## Fuera de alcance inicial

- Diagnóstico de irregularidades o trastornos menstruales.
- Predicción de ovulación/fertilidad o anticoncepción.
- Ajustes automáticos de calorías/macros.
- IA que interprete síntomas o recomiende tratamientos.
- Integración con wearables o datos hormonales.
- Reglas de entrenamiento rígidas asociadas a una fase.

## Condición para lanzamiento

No desplegar esta función hasta completar revisión técnica, pruebas de aislamiento y eliminación, revisión de privacidad y validación del contenido educativo por una persona profesional cualificada en salud/ejercicio.
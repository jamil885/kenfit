# Inicialización del catálogo de entrenamiento en producción

El catálogo ampliado de máquinas, poleas y ejercicios complementarios se inicializa con
`backend/app/seed_gym_catalog.py`. Este paso es independiente de las migraciones y no debe
sustituirse por `app.seed`, porque ese seeder también carga datos de demostración.

## Procedimiento de release

1. Desplegar el código y aplicar las migraciones de Alembic hasta `head`.
2. Ejecutar una sola vez por entorno, usando las mismas variables de conexión de la API:

   ```bash
   cd backend
   python -m app.seed_gym_catalog
   ```

3. Verificar que el comando termina con código cero y que la tabla `exercises` contiene
   ejercicios de sistema con `equipment` igual a `machine` o `cable`.
4. Verificar desde la API autenticada que el catálogo devuelve los ejercicios nuevos y que
   sus relaciones de grupos musculares están presentes.
5. Solo entonces habilitar o anunciar la generación de planes para perfiles de gimnasio.

El seeder es idempotente: puede repetirse para reconciliar los metadatos del catálogo sin
duplicar los ejercicios ni las relaciones existentes. No ejecutar contra producción desde CI.
El pipeline valida código y migraciones; no debe tener credenciales ni modificar datos reales.

## Rollback

Si la verificación falla, no habilitar la función de gimnasio. Corregir el catálogo y volver
a ejecutar el seeder; no borrar ejercicios de sistema manualmente como primer recurso.

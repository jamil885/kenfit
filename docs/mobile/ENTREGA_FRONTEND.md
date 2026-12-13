# Entrega inicial del frontend móvil

## Lo implementado

| Área | Flujos |
|---|---|
| Acceso | Registro, login, validación, mostrar/ocultar password, restauración de sesión y logout con revocación del token en backend |
| Perfil | Onboarding en tres pasos y edición de datos, objetivo, experiencia, días, duración, equipo y disciplina |
| Inicio | Plan más reciente, resumen de nutrición del día y métricas de progreso |
| Entreno | Catálogo de planes, sesiones y splits; generación inicial; calendario por semanas y días |
| Ejecución | Registro de series reales por repeticiones, tiempo o distancia; carga y RPE; cronómetro y descanso |
| Sesiones propias | Crear ejercicios, crear sesiones, duplicar oficiales y editar una sesión privada |
| Historial | Registro completo/parcial/omitido; prescripción frente a resultados y sugerencias de progresión |
| Nutrición | Catálogo con búsqueda en español, alimentos propios, porciones específicas del alimento, registro por gramos/porción/porción estándar, cálculo previo, eliminación de comidas y consulta por fecha |
| Metas | Estimación vista previa y guardado explícito de calorías/macros |
| Progreso | Peso por fecha, evolución relativa y lista de sesiones registradas |
| Demostración | Experiencia separada con estado en memoria y señalización constante de datos de ejemplo |

## Diseño

Interfaz en español, fondo oscuro y acentos verde lima/mint. Cinco pestañas: Inicio, Entreno, Nutrición, Progreso y Perfil. Componentes compartidos para tarjetas, formularios, errores, vacíos, cargas y botones.

La vista web incluida es una compilación del mismo código React Native. Las capturas disponibles en `screenshots/` corresponden a esa vista en un tamaño de 390 × 844; no son fotografías de un dispositivo nativo.

## Arquitectura

- `App.tsx`: navegación y proveedores.
- `src/state/Session.tsx`: sesión, restauración y perfil.
- `src/lib/api.ts`: cliente tipado, Bearer, timeout, errores, paginación y 401.
- `src/lib/storage.ts`: SecureStore nativo; en web, el token permanece solo en memoria.
- `src/lib/demo.ts`: datos y operaciones de ejemplo; nunca llama a la API.
- `src/screens/`: pantallas de cada flujo.
- `src/components/ui.tsx` y `src/theme.ts`: sistema visual compartido.
- `tests/core.test.ts`: pruebas de lógica y comunicación.
- `scripts/e2e-web.cjs`: recorrido contra FastAPI con SQLite aislado.

TanStack Query administra caché, cargas y recargas. La caché se vacía al cambiar de sesión; las escrituras invalidan los datos relacionados. La identidad y los permisos definitivos se validan en el backend.

## Estado de validación

La ejecución CI anterior a las últimas modificaciones confirmó que el trabajo móvil pasaba TypeScript, pruebas, formato y exportación web. Desde entonces se conectaron las porciones específicas, la localización y el logout revocable; estos cambios quedan pendientes de la validación integral al final de las fases.

La exportación web y los paquetes JavaScript/Hermes verifican compilación, pero no producen un APK/IPA ni sustituyen las pruebas en dispositivos Android reales.

## Pendiente para una app publicable

1. Ejecutar y revisar Android/iOS reales: teclado, áreas seguras, navegación atrás, SecureStore, accesibilidad, red y ciclo de vida.
2. Repetir la integración con PostgreSQL en la PC principal.
3. Completar verificación de email y decidir si se necesita refresh token. Recuperación, eliminación de cuenta y revocación de sesión al cerrar sesión ya están integradas; deben validarse en el entorno real.
4. Incorporar editores avanzados de splits/planes, activación de un plan con fecha inicial, cambios de fases y selección de entrenamiento por fecha.
5. Guardar borradores y una cola de registros offline. Actualmente, cerrar una pantalla puede perder un borrador sin guardar; el modo real necesita conexión.
6. Añadir historial/versionado completo de plantillas, contenido compartido, recursos multimedia y automatización avanzada.
7. Sustituir catálogo demo y revisar reglas deportivas/nutricionales con profesionales.
8. Ajustar icono final, pantalla de arranque, identificadores de tienda, HTTPS, builds, privacidad y publicación.

La app almacena el access token nativo mediante SecureStore. Al recibir un 401, limpia la sesión y pide entrar de nuevo; no inventa un endpoint de refresh. El logout intenta revocar el token en el servidor mediante `/auth/logout` y siempre limpia la sesión local, incluso si la red falla. La recuperación de contraseña y el logout incrementan `token_version`, invalidando todos los access tokens emitidos anteriormente para esa cuenta.

La vista de peso utiliza una escala relativa etiquetada; el peso no se presenta como única medida de progreso. Las estimaciones nutricionales se revisan antes de guardarlas. El registro de entrenamiento exige marcar lo realizado; no convierte la prescripción automáticamente en un resultado.

## Fuentes técnicas

- Expo: https://docs.expo.dev/get-started/create-a-project/
- Expo SecureStore: https://docs.expo.dev/versions/latest/sdk/securestore/
- Versiones nativas alineadas con `expo/bundledNativeModules.json` del SDK instalado y fijadas por `package-lock.json`.

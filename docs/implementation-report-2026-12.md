# Informe técnico de implementación — KenFit

**Fecha:** 16 de diciembre de 2026  
**Rama:** `feature/training-engine-evidence-v2`  
**Pull request:** [#8 — Multi-discipline training engine, performance tracking and female-athlete lifecycle support](https://github.com/jamil885/kenfit/pull/8)  
**Estado:** Draft; no fusionado con `main`, no desplegado.

## 1. Resumen ejecutivo

Se implementaron los nueve componentes solicitados en el motor de entrenamiento y la aplicación móvil. El resultado es un sistema de inicio mult disciplina, con catálogo clasificado, volumen semanal estimado, periodización por semanas, generadores específicos, métricas avanzadas y orientación educativa para distintas etapas de vida de las atletas.

La implementación está validada por CI en el commit de código `1aef79b4e4b7704185e80d93a1b08ab0490081c8`. Los commits posteriores solo ajustaron documentación y referencias bibliográficas.

**Conclusión principal:** KenFit ya cuenta con una base funcional para los nueve frentes, pero todavía no debe venderse como un motor experto de alto rendimiento ni como una plataforma clínica. El catálogo, la periodización y el cálculo de volumen son versiones iniciales basadas en reglas explícitas. La información de embarazo, posparto y menopausia es educativa y no autoriza entrenamientos clínicamente.

## 2. Implementación de los nueve aspectos

### 2.1 Catálogo de ejercicios

Se agregaron **49 ejercicios clasificados** que abarcan fuerza, ciclismo, calistenia, halterofilia olímpica, potencia, acondicionamiento, entrenamiento híbrido y resistencia general. Se conservan los ejercicios existentes de running y movilidad.

Cada entrada del catálogo define disciplina, equipo, dificultad, tipo de ejercicio, modalidad/patrón de movimiento, instrucciones y grupos musculares primarios/secundarios. El seed es idempotente y no sobrescribe contenido creado por usuarios.

### 2.2 Volumen semanal por grupo muscular

Se añadió el endpoint:

`GET /training-plans/{id}/weekly-volume?week=N`

Entrega series directas, frecuencia semanal y una estimación ponderada por grupo muscular. La convención es 1.0 por serie cuando el músculo está clasificado como primario y 0.5 cuando es secundario. Se excluye el trabajo aeróbico del cómputo de series de hipertrofia.

**Límite:** esta ponderación es una regla contable transparente, no una medida fisiológica validada. No representa de forma completa el esfuerzo/RIR, rango de movimiento, técnica, longitud muscular, fatiga ni respuesta individual.

### 2.3 Periodización y progresión semanal

La generación crea sesiones distintas para cada semana, en vez de repetir los mismos identificadores de entrenamiento durante todo el plan. La estructura incluye fases base, construcción, descarga y taper. Las dosis semanales varían series, repeticiones o duración según disciplina.

Se usan RPE y talk test cuando no hay pruebas individuales. KenFit no inventa 1RM, FTP, umbrales de lactato ni zonas cardíacas.

### 2.4 Generador de ciclismo

Se incorporaron bloques diferenciados de calentamiento, resistencia aeróbica, tempo, intervalos de alta intensidad, giro de recuperación y enfriamiento. Las sesiones para principiantes evitan el bloque de alta intensidad. La duración y el número de intervalos varían por semana.

Para zonas de potencia o frecuencia cardíaca se requieren pruebas individuales y, en una etapa posterior, integración con dispositivos.

### 2.5 Calistenia y halterofilia

La calistenia incorpora prescripciones y señales de progresión basadas en asistencia, palanca, rango y repeticiones, sin asumir que siempre se necesita carga externa. La progresión individual todavía no se almacena como un estado propio del atleta.

La halterofilia incluye trabajo técnico de snatch, clean, jerk/footwork y ejercicios de apoyo como pulls y sentadillas. Se prioriza carga submáxima, calidad técnica y detener la serie ante errores de trayectoria, recepción o equilibrio.

### 2.6 Potencia y acondicionamiento

La potencia utiliza bajo volumen, repeticiones reducidas, pausas amplias y criterios de parada cuando cae la calidad del movimiento. El acondicionamiento utiliza intervalos repetibles y recuperación, en lugar de esfuerzos máximos por defecto.

### 2.7 Programación híbrida

Los planes híbridos combinan bloques de fuerza y resistencia, pero conservan sus prescripciones y métricas separadas. El generador incluye la indicación de no aumentar automáticamente ambos componentes en la misma semana.

No es todavía un plan específico de HYROX, triatlón u otra competición; tampoco existe un algoritmo automático de gestión de interferencia entre modalidades.

### 2.8 Seguimiento avanzado del rendimiento

Los registros de sesión aceptan RPE global, frecuencia cardíaca media/máxima, potencia media/normalizada, cadencia y desnivel, además de los registros previos de duración, carga y resultados por serie.

Se añadió:

`GET /progress/performance?days=90`

El endpoint entrega promedios descriptivos, sesiones recientes y carga semanal estimada como RPE de sesión × duración en minutos. La carga es un indicador interno de seguimiento, no un diagnóstico ni una predicción de rendimiento.

### 2.9 Embarazo, posparto y menopausia

Se añadió:

`GET /recommendations/life-stage?stage=pregnancy|postpartum|perimenopause|menopause`

La pantalla de entrenamiento permite seleccionar cada etapa y consultar recomendaciones.

- **Embarazo:** orientación general de actividad para embarazos sin contraindicaciones, con revisión obstétrica y señales para suspender y consultar.
- **Posparto:** retorno gradual y basado en síntomas; el tiempo transcurrido desde el parto no funciona como autorización automática para correr, saltar o entrenar a alta intensidad.
- **Perimenopausia y menopausia:** fuerza, actividad aeróbica, recuperación y conciencia de salud ósea; no se diagnostica osteoporosis ni se recomiendan tratamientos hormonales.

No se almacenan automáticamente datos de estas etapas ni se genera una autorización clínica. Los síntomas de alarma, complicaciones, dolor, síntomas de suelo pélvico y decisiones de retorno a alto impacto requieren valoración profesional.

## 3. Cambios técnicos

- Nuevo motor: `backend/app/engine/advanced_training.py`.
- Generador semanal y mult disciplina: `backend/app/engine/workout_generator.py`.
- Servicio de planes: `backend/app/services/recommendations.py`.
- Catálogo y relaciones musculares: `backend/app/seed.py`.
- Nuevos endpoints de volumen, rendimiento y etapa de vida.
- Migración Alembic `e6f8c2a91d40`, que agrega campos opcionales de rendimiento a `workout_logs`.
- Actualizaciones móviles en Training, Plan, Workout, Progress, Log Detail y tipos compartidos.
- Evidencia y límites documentados en `docs/training-evidence.md`.

## 4. Validación

El CI completo pasó en el commit de código `1aef79b4e4b7704185e80d93a1b08ab0490081c8`:

| Validación | Resultado |
|---|---|
| Pytest con SQLite | Correcto |
| Pytest con PostgreSQL 17 | Correcto |
| Ruff | Correcto |
| TypeScript typecheck | Correcto |
| Pruebas móviles | Correcto |
| Prettier | Correcto |
| Exportación web | Correcto |

La migración fue ejecutada en la validación con PostgreSQL 17. El commit posterior `e302e32cfd0f8a3f841b6ee2d5c2f033f85ae726` solo aclara el alcance de la documentación.

## 5. Fuentes y jerarquía de evidencia

Se priorizaron guías y posicionamientos de organismos científicos, consensos internacionales y guías clínicas; después, revisiones sistemáticas/metaanálisis; y, cuando la evidencia experimental es escasa, consensos Delphi. No se usaron blogs de entrenamiento como fundamento principal.

1. **ACSM (2026), Position Stand de entrenamiento de fuerza.** Revisión paraguas de 137 revisiones sistemáticas y más de 30,000 participantes. Fundamenta prescripciones de fuerza, hipertrofia y potencia, y evita afirmar que una periodización compleja sea superior para todos. https://pubmed.ncbi.nlm.nih.gov/41843416/
2. **NSCA (2026), Female Athlete Position Statement, Part I y Part II.** Considera ciclo de vida, salud, lesión, adaptación y diseño de programas; sostiene la individualización y los principios generales de sobrecarga progresiva. https://pubmed.ncbi.nlm.nih.gov/42383448/ y https://pubmed.ncbi.nlm.nih.gov/42283375/
3. **IOC (2025), Optimizing Performance of the Elite Athlete.** Advierte que las aplicaciones de ciclo no justifican prescripciones universales por fase; recomienda enfoque individual y atención a síntomas. https://pmc.ncbi.nlm.nih.gov/articles/PMC12334928/
4. **IOC (2023), REDs Consensus Statement.** Define límites de derivación para baja disponibilidad energética problemática y riesgos multisistémicos. https://bjsm.bmj.com/content/57/17/1073
5. **Female Athlete Triad Coalition (2025), consenso actualizado.** Apoya evaluación clínica individual y abordaje multidisciplinario de energía, función reproductiva y salud ósea. https://pmc.ncbi.nlm.nih.gov/articles/PMC12982345/
6. **ACOG Committee Opinion 804 (2020).** Guía clínica de actividad física durante embarazo y posparto. https://pubmed.ncbi.nlm.nih.gov/32217980/
7. **WHO (2020), Guidelines on Physical Activity and Sedentary Behaviour.** Guía de salud pública con recomendaciones para personas embarazadas y en posparto. https://www.who.int/publications/i/item/9789240015128
8. **Canadian postpartum physical-activity guideline (2025).** Orienta progresión gradual, individualizada y basada en síntomas. https://bjsm.bmj.com/content/59/8/515
9. **Postpartum return-to-running Delphi consensus (2024).** Consenso de expertos para retorno gradual y seguimiento de síntomas; reconoce vacíos de evidencia. https://bjsm.bmj.com/content/early/2024/01/08/bjsports-2023-107490
10. **Cycling periodization systematic review (2023).** Revisa siete estudios y no encuentra un modelo de periodización universalmente superior. https://pubmed.ncbi.nlm.nih.gov/36640771/
11. **Concurrent training systematic review and meta-analysis (2024).** Revisa 59 estudios; se usa para evitar reglas simplistas sobre interferencia entre fuerza y resistencia. https://pubmed.ncbi.nlm.nih.gov/37847373/
12. **Resistance training in postmenopausal women, systematic review and meta-analysis (2024).** Evidencia favorable para capacidad física y fuerza, con incertidumbre sobre efectos óseos. https://pubmed.ncbi.nlm.nih.gov/38353251/
13. **North American Menopause Society (2022), Hormone Therapy Position Statement.** Sustenta que terapia hormonal es una decisión clínica individualizada, fuera del alcance de recomendaciones automáticas de una app. https://pubmed.ncbi.nlm.nih.gov/35797481/

## 6. Conclusiones y próximos pasos

Los nueve frentes están implementados a nivel de motor inicial y flujos móviles. La base ya permite extender KenFit hacia un sistema de entrenamiento más serio y medible.

Antes de producción se recomienda:
1. Ejecutar la migración `e6f8c2a91d40` en staging, con respaldo y verificación de datos.
2. Verificar el seed del catálogo en staging y revisar los ejercicios con un entrenador certificado.
3. Validar el cálculo de volumen con revisión experta y mejorar la taxonomía muscular.
4. Integrar dispositivos de ciclismo y pruebas individuales para FTP/umbrales.
5. Persistir progresiones individuales de calistenia y añadir pruebas de rendimiento por disciplina.
6. Someter embarazo, posparto, menopausia y salud femenina a revisión de profesionales de obstetricia, fisioterapia de suelo pélvico y medicina deportiva.
7. Fusionar el PR y reconstruir el APK únicamente después de la revisión y aprobación.

**Decisión de release:** mantener el PR en Draft. No se modificó `main`, no se desplegó producción y no se generó un APK nuevo.

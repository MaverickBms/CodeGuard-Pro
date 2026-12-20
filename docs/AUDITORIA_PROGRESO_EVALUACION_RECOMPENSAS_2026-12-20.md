# Auditoría estática: progreso académico, evaluaciones y recompensas

**Fecha:** 2026-12-20  
**Rama de referencia del código inspeccionado:** `feature/academic-experience-linux`  
**Rama que contiene este informe:** `feature/learning-paths-specializations`  
**Tipo de revisión:** lectura estática de modelos, servicios y pruebas. No se ejecutó la suite en este entorno.

## 1. Alcance

Se revisaron los siguientes componentes:

- `apps/roadmaps/models.py`: `Progreso`, `CumplimientoCriterio`, relaciones y restricciones.
- `apps/roadmaps/attempts.py`: registro de intentos, evaluación estática y finalización de lecciones.
- `apps/roadmaps/services.py`: cálculo de avance, prerrequisitos, reapertura y contenido activo.
- `apps/roadmaps/services_evaluacion.py`: evaluación, aprobación de módulos/etapas y cumplimiento de criterios.
- `apps/roadmaps/models_evaluacion.py`: quizzes y evidencia de resultados.
- `apps/gamification/models.py` y `apps/gamification/services.py`: monedas, logros, misiones, rachas y estado del mundo.
- Pruebas existentes de `apps/roadmaps/tests/test_attempts.py`, `test_evaluacion.py` y `apps/gamification/tests/test_gamification.py`.

No se inspeccionó aquí la ejecución del juego en navegador ni todos los controladores de misiones del mundo. Las conclusiones se limitan a los servicios citados.

## 2. Hallazgos positivos confirmados

### 2.1. El progreso académico tiene una identidad canónica por recurso

El modelo `Progreso` guarda usuario y referencias a etapa, módulo, lección o actividad. Sus restricciones parciales evitan duplicar el registro del mismo usuario y objetivo académico. En particular, la lección tiene unicidad por usuario y lección, no por ruta de aprendizaje.

**Implicación para especializaciones:** es una base favorable para que un recurso compartido entre ASCENSO y varias rutas se complete una sola vez. La futura matrícula/ruta debe consultar ese progreso, no crear una copia por especialización.

### 2.2. La finalización académica está separada del simple porcentaje

`recalcular_progreso_etapa` calcula el porcentaje de lecciones y explícitamente no convierte el 100 % de cobertura en aprobación. `marcar_leccion` y `marcar_etapa` rechazan la finalización manual; la aprobación debe proceder de evidencia y criterios.

### 2.3. Los ejercicios pendientes y las coincidencias estáticas no son aprobación por defecto

- Sin evaluador activo, el intento queda en `pendiente_revision`.
- `codigo_contiene` puede producir `criterios_cumplidos` cuando `permite_completar_leccion=False`.
- `_completar_leccion_si_corresponde` exige evidencia con resultado `aprobado` para todos los ejercicios obligatorios y evaluadores que permitan completar.
- El servicio solo intenta completar la lección cuando el resultado del intento es exactamente `aprobado`.

Las pruebas existentes incluyen `test_comprobacion_estatica_no_completa_la_leccion_por_defecto` y verifican que el resultado de coincidencia estática no complete por sí solo la lección.

**Precaución:** el tipo `codigo_contiene` puede configurarse con `permite_completar_leccion=True`, y existe una prueba que demuestra ese comportamiento. Es una regla configurable, no un evaluador semántico ni una ejecución del código. Para ejercicios que acrediten competencias prácticas complejas, no debe utilizarse como única prueba de dominio.

### 2.4. Los quizzes abiertos no se autoaprueban

El servicio de evaluación marca revisión pendiente para preguntas abiertas y no considera aprobado el resultado global si hay revisión pendiente. La tutoría IA no decide la aprobación académica.

### 2.5. La aprobación de una etapa requiere prerrequisitos y criterios

La ruta de aprobación de examen:
1. comprueba que el resultado esté aprobado y no requiera revisión;
2. comprueba el umbral;
3. registra cumplimientos de criterios de tipo evaluación;
4. respeta los prerrequisitos;
5. comprueba criterios obligatorios pendientes;
6. solo entonces cambia el progreso de etapa a completado.

### 2.6. Las recompensas monetarias tienen protecciones idempotentes

- `TransaccionMoneda` tiene una restricción única por usuario, tipo y referencia no vacía.
- `acreditar_monedas` bloquea el perfil antes de comprobar una referencia existente.
- `recompensar_evento_academico` crea referencias deterministas por evento, objeto y usuario.
- Los eventos repetidos no vuelven a incrementar misiones ni rachas.
- `LogroObtenido` y `MisionProgreso` tienen unicidad por usuario y definición.

Las pruebas de gamificación cubren acreditación idempotente, logros, misiones y repetición de eventos.

## 3. Hallazgos que requieren atención

### H-01 — Errores de recompensa de finalización de etapa se silencian

**Severidad:** media (observabilidad y soporte).  
**Ubicación:** `apps/roadmaps/services_evaluacion.py`, función `_intentar_completar_etapa`.

Tras completar una etapa, el servicio intenta conceder monedas y evaluar logros. El bloque captura cualquier excepción con `except Exception: pass`. A diferencia de la ruta de finalización de módulo, que registra la excepción mediante `logger.exception`, esta ruta oculta por completo el fallo.

**Impacto:** la etapa puede quedar correctamente aprobada mientras el usuario no recibe la recompensa esperada y no queda un registro útil para diagnosticarlo.

**Corrección propuesta:** sustituir el silencio por `logger.exception`, conservando la regla de que un fallo cosmético no revierta una aprobación académica ya persistida. Añadir una prueba que provoque el fallo y compruebe simultáneamente el log y la permanencia de la aprobación.

**Estado posterior de la auditoría:** esta corrección ya está implementada en la rama separada `fix/academic-reward-observability`; se añadió una prueba de regresión que verifica el log y la persistencia de la aprobación. La prueba todavía no se ha ejecutado localmente ni en CI.

### H-02 — El cálculo de logros convierte errores de consulta en cero sin registro

**Severidad:** baja-media.  
**Ubicación:** `apps/gamification/services.py`, función `evaluar_logros_academicos`.

Las consultas de módulos y etapas completadas están dentro de bloques `except Exception` que asignan cero. Un fallo de base de datos o de esquema puede interpretarse como ausencia de progreso y dejar logros sin conceder, sin diagnóstico.

**Corrección implementada en `fix/academic-logros-observability`:** los errores de consulta ya no se convierten en cero; se propagan al límite de servicio para su registro. Se añadió una prueba de regresión que simula `DatabaseError` y comprueba que el fallo no se interpreta como ausencia de progreso. La ejecución de la prueba sigue pendiente.

### H-03 — Reapertura de prerrequisitos y acceso a etapas dependientes

**Severidad:** media. **Estado:** política conservadora implementada; prueba añadida, ejecución pendiente.  
**Ubicación:** `apps/roadmaps/services.py`, función `marcar_etapa`.

La reapertura cambia el estado de la etapa seleccionada, pero no recalcula ni revierte el progreso de las etapas posteriores. A su vez, los accesos a etapas vuelven a comprobar los prerrequisitos actuales.

**Impacto potencial:** una etapa posterior puede conservar un estado `completado` en los datos y, a la vez, resultar bloqueada al acceder porque su prerrequisito fue reabierto. No hay una política documentada de invalidación en cascada, conservación histórica o desbloqueo permanente.

**Política adoptada e implementada en `fix/roadmap-prerequisite-reopening`:**

- Reabrir una etapa cambia únicamente el progreso de esa etapa; no elimina ni reinicia las aprobaciones posteriores.
- Una etapa posterior que ya está completada conserva su acceso aunque uno de sus prerrequisitos se haya reabierto. El conocimiento demostrado no se invalida retroactivamente.
- Una etapa posterior que todavía no está completada sigue bloqueada hasta que todos sus prerrequisitos vuelvan a estar completados.
- No se revocan monedas, logros ni recompensas históricas por reabrir una etapa.
- Se añadió una prueba de regresión que comprueba que una etapa posterior aprobada permanece accesible y que una etapa nueva dependiente sigue bloqueada.

Esta política evita cascadas destructivas y mantiene coherentes los estados visibles con el aprendizaje ya demostrado.

### H-04 — Las recompensas académicas actuales son monedas; la experiencia del mundo es otro estado

**Severidad:** decisión de arquitectura para rutas.  
**Ubicación:** `apps/gamification/services.py` y modelo `EstadoMundo`.

Los servicios de evaluación académica llaman a `recompensar_evento_academico`, que acredita monedas, actualiza racha y misiones. El modelo `EstadoMundo` contiene un campo `experiencia` separado. En el flujo revisado no se observa una concesión de esa experiencia por aprobar una lección, módulo o etapa.

**Implicación:** no describir XP de juego y monedas académicas como una misma recompensa. Antes de añadir hitos de especialización, definir qué recompensa pertenece al aprendizaje, cuál al juego y cuál es solo cosmética.

### H-05 — El módulo puede completarse mediante un quiz aprobado sin que todas sus lecciones estén marcadas como completadas

**Severidad:** requiere confirmar intención pedagógica.  
**Ubicación:** `apps/roadmaps/services_evaluacion.py`, función `actualizar_progreso_por_evaluacion`.

Cuando un quiz asociado a un módulo queda aprobado, el servicio marca el progreso del módulo como completado. No exige que todas las lecciones del módulo estén completadas individualmente.

**Impacto potencial:** la homologación por evaluación permite demostrar dominio sin recorrer cada lección. Esto puede ser correcto y útil para estudiantes con conocimientos previos, pero debe distinguirse en la interfaz entre «completado por estudio» y «homologado por evaluación» si esa diferencia importa para los objetivos pedagógicos o las rutas.

**Recomendación:** conservar la posibilidad de diagnóstico/homologación, pero guardar el origen de la finalización y los criterios demostrados. No usar una etiqueta única que oculte cómo se alcanzó el resultado.

## 4. Recompensas observadas en el flujo académico

En el servicio revisado se encuentran estas recompensas:

| Evento | Monedas | Referencia idempotente |
|---|---:|---|
| Módulo completado por evaluación | 15 | `evento:modulo_completado:<id>:usuario:<id>` |
| Etapa completada por criterios | 50 | `evento:etapa_completada:<id>:usuario:<id>` |
| Logros | Configurable | `logro:<id>:usuario:<id>` |
| Misiones | Configurable | `mision:<id>:usuario:<id>` |

Estos valores proceden del código inspeccionado, no de una especificación de balance aprobada. Deben tratarse como valores actuales de implementación, no como economía definitiva.

## 5. Implicaciones para rutas de aprendizaje

1. **No duplicar `Progreso`:** una ruta debe componer recursos canónicos. El porcentaje de la ruta se deriva del progreso y de sus pasos obligatorios.
2. **No recompensar por ruta y por recurso a la vez:** completar una lección compartida no debe volver a otorgar monedas por aparecer en una segunda especialización.
3. **Hitos con identidad propia:** si una ruta otorga una recompensa de cierre, su evento debe tener referencia idempotente que incluya versión de ruta, matrícula y hito.
4. **No homologar con pruebas débiles:** un diagnóstico debe utilizar evaluadores aprobados para la competencia concreta; coincidencias de texto no bastan para habilidades complejas.
5. **Conservar el origen de finalización:** distinguir aprendizaje guiado, evaluación diagnóstica, homologación y revisión humana.
6. **Resolver reapertura y dependencias:** las rutas añaden otra capa de prerrequisitos; su comportamiento debe estar definido antes de desarrollar el modelo.
7. **Separar monedas y XP:** no añadir XP automáticamente al progreso académico sin una especificación y pruebas de economía.

## 6. Plan de corrección priorizado

| Prioridad | Trabajo | Criterio de cierre |
|---|---|---|
| P1 | Definir política de reapertura de prerrequisitos | Resuelto en `fix/roadmap-prerequisite-reopening`; prueba añadida, ejecución pendiente |
| P1 | Registrar origen de finalización/homologación | Historial auditable y presentación inequívoca |
| P2 | Registrar excepciones en recompensa de etapa | Error visible en logs; aprobación académica preservada |
| P2 | Registrar fallos de consulta en logros | Implementado en `fix/academic-logros-observability`; prueba añadida, ejecución pendiente |
| P2 | Definir economía de rutas y mundo | Tabla de eventos y recompensas idempotentes aprobada |
| P2 | Añadir pruebas de integración ruta→recurso→recompensa | Recurso compartido no duplica progreso ni recompensas |

## 7. Límites de esta auditoría

- Es una revisión estática del código de `feature/academic-experience-linux`.
- No se ejecutó Django, Electron ni la suite de gamificación en este entorno. La prueba de reapertura añadida tampoco se ha ejecutado localmente ni en CI.
- No se hizo prueba de concurrencia real ni análisis de datos de usuarios.
- No se inspeccionó todo el subsistema del mundo virtual.
- No se modificó código productivo como parte de este informe.

**Conclusión:** la base de progreso y recompensas tiene protecciones útiles para construir especializaciones sin duplicar el avance. La política de reapertura ya está definida e implementada; permanecen pendientes el origen auditable de homologaciones, la economía de recompensas entre mundo y aprendizaje y las pruebas integradas ruta→recurso→recompensa. Las correcciones de observabilidad están implementadas en la rama apilada correspondiente, con pruebas aún por ejecutar.

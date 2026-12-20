# Changelog

## [Unreleased] - fix/roadmap-prerequisite-reopening

### Fixed
- Reabrir un prerrequisito ya no bloquea retroactivamente el acceso a etapas posteriores que el estudiante ya aprobó. Las etapas posteriores incompletas siguen bloqueadas hasta cumplir sus dependencias.
- La reapertura continúa afectando solo a la etapa solicitada; no reinicia progreso descendiente ni revoca recompensas históricas.

### Tests
- Añadida prueba de regresión para la preservación de acceso y progreso de etapas aprobadas. Ejecución pendiente en entorno Django.


## [Unreleased] - feature/learning-path-enrollments

### Added
- Primera base de dominio para especializaciones y cursos independientes: catálogo de rutas, versiones, pasos que referencian recursos canónicos ASCENSO y matrículas por usuario/versión.
- Restricciones para evitar pasos duplicados, referencias múltiples en un paso y más de una ruta principal activa por usuario.
- Puerta mínima de disponibilidad (no sustituye la revisión pedagógica integral): cada lección incluida debe tener contenido legado completo publicado, versión editorial publicada o pertenecer a un paquete offline activo. Se rechazan pasos que solapen etapas, módulos y lecciones ya incluidas. Las rutas archivadas no se pueden publicar y cada ruta necesita al menos un paso obligatorio.
- Servicios transaccionales para publicar versiones, matricular/reactivar, pausar, cambiar la ruta principal y calcular el avance a partir de `Progreso` sin duplicarlo ni conceder recompensas.
- Administración Django con publicación mediante el servicio de validación editorial y pruebas de integridad, versionado, matrículas y progreso compartido.
- Explorador conectado al catálogo publicado, página de detalle de ruta, matrícula idempotente, pausa/reactivación y cambio de ruta principal. Las acciones se limitan al propietario de la matrícula y conservan versiones históricas.
- El cierre automático de matrículas sigue reservado hasta definir cómo se representa una ruta ya completada cuando uno de sus recursos se reabre.

### Safety
- Los pasos y metadatos de una versión publicada quedan protegidos contra edición/eliminación ordinaria; los cambios curriculares requieren una nueva versión. La administración no permite borrar rutas/versiones ni matrículas para conservar el historial.
- No se cargan ni publican rutas de ejemplo. La inscripción desde la interfaz está disponible únicamente para rutas que un editor haya publicado.
- El workflow CI valida ahora PR apilados sobre ramas `feature/**`; el empaquetado Windows queda limitado a PR hacia `main`/`release`. Migración y pruebas añadidas; ejecución pendiente en entorno Django con dependencias.


## [Unreleased] - fix/academic-logros-observability

### Fixed
- Los fallos de consulta del progreso al evaluar logros académicos ya no se convierten silenciosamente en cero; se propagan al límite de servicio para quedar registrados. Los fallos de recompensa/logros tras aprobar una etapa también quedan registrados sin revertir la aprobación académica.

### Tests
- Añadida una prueba que verifica que un error de base de datos al consultar progreso no se interpreta como ausencia de progreso. Ejecución pendiente en entorno con dependencias.

## [Unreleased] - feature/learning-hub-catalog

### Added
- Primera vista funcional de exploración de aprendizaje: acceso a ASCENSO, especializaciones claramente etiquetadas como en diseño/planificadas y búsqueda GET de lecciones con contenido legado publicado, versión editorial activa o paquete offline activo. Añadidos navegación lateral/móvil, CTA principal del dashboard, estilos responsive y pruebas de navegación/visibilidad editorial/búsqueda; ejecución de pruebas pendiente.

## [Unreleased] - feature/learning-paths-specializations

### Added
- Especificación de experiencia de elección: entrada libre a ASCENSO, especializaciones o aprendizaje puntual; microcopy, flujos de primera visita y retorno, búsqueda y estados editoriales, cambio de ruta, combinación de especializaciones y criterios de aceptación. Documento de diseño; no implica implementación funcional.
- Documento de diseño de rutas de aprendizaje y especializaciones: modalidades ASCENSO integral, rutas profesionales y cursos independientes; versionado, matrículas, progreso canónico compartido, diagnóstico controlado, reglas de recompensas, criterios de aceptación y plan de implementación. La propuesta no activa rutas ni modifica el currículo o el progreso existente.
- Matriz preliminar de mapeo de las 33 etapas ASCENSO 3.1 a 12 familias de especialización, con etapas compartidas, secuencias candidatas, brechas curriculares y rutas piloto recomendadas. No activa rutas ni declara contenido disponible.
- Auditoría estática de progreso, evaluación y recompensas: confirma progreso canónico reutilizable e idempotencia monetaria; documenta reapertura de prerrequisitos, homologación por quiz, fallos de observabilidad y separación entre monedas y experiencia del mundo. No modifica lógica productiva.


## [Unreleased] - feature/academic-experience-linux

### Added
- Continuidad global de aprendizaje en dashboard (siguiente lección pendiente real, respeto de prerrequisitos y estado bloqueado).
- Navegación anterior/siguiente en lecciones y CTA de continuación en detalle de etapa.
- Pruebas de seguridad/comportamiento de evaluaciones: aislamiento por usuario, rechazo de borradores en servicio, payloads inválidos/IDs ajenos, bloqueo por prerrequisitos, duplicado accidental y reintentos legítimos.
- Prueba de consultas acotadas para navegación de lección.
- Plantilla editorial reutilizable de lección (`docs/PLANTILLA_EDITORIAL_LECCION.md`, `docs/plantillas/leccion_editorial.template.json`).

### Changed
- Optimización de navegación de lección: consultas vecinas ordenadas en BD (sin cargar todo el roadmap en memoria).
- UI de continuación de etapa: estilos reutilizables (sin inline styles añadidos para el bloque de continuidad).

### Security
- `evaluar_quiz` rechaza evaluaciones no publicadas (defensa en profundidad).
- Guardia contra doble envío accidental idéntico en ventana corta (no bloquea reintentos legítimos con respuestas distintas).

### Added (iteration 4)
- Adaptador editorial `apps/roadmaps/editorial_adapter.py`: valida estructura authoring y genera documentos importables v1 con UUID deterministas (sin escrituras en `--validar`).
- Comando `contenido_editorial`: `--validar`, `--generar`, `--dry-run`, `--importar` (transaccional, idempotente, borrador; sin publicación).
- Pruebas de adaptador/importación (estructura real módulo 0.1, UUID estables, idempotencia, preservación de progreso, no publicación).
- Prueba de consultas acotadas para continuación global en dashboard.

### Changed (iteration 4)
- `_continuar_aprendizaje()` en dashboard: evita precarga masiva de módulos/lecciones; consulta por etapa en orden curricular.
- Plantilla editorial alineada al formato real de `contenido_academico_0_1.json`.

### Known limitations
- Campos editoriales sin representación directa en snapshot v1 (videos, `evaluador`/pista por ejercicio, nivel de ejemplo) se reportan explícitamente; se preservan en la fuente authoring y requieren flujo editorial extendido para importación completa.
- La guardia de duplicado de quiz es por ventana de 10s + payload idéntico (no clave de idempotencia explícita por intento).

### Fixed (iteration 5)
- `load_authoring_json` rechaza claves JSON duplicadas (todos los niveles), JSON inválido/codificación incorrecta y profundidad excesiva.
- Validación editorial estricta de tipos (rechaza bool como entero, tipos incorrectos, claves raíz desconocidas).

### Added (iteration 5)
- Soporte opcional de `id` estable en ejemplos/ejercicios del authoring para conservar UUID ante renombre/reorden; esquema heredado orden+titulo mantenido por compatibilidad.
- Pruebas de rechazo de duplicados JSON, tipos estrictos, identidad estable de UUID y escalabilidad de dashboard (33 etapas/330 lecciones).

### Notes
- Medición dashboard `_continuar_aprendizaje`: 21 consultas para 33 etapas / 66 módulos / 330 lecciones (sin escala por lección/módulo).
- Campos no representados en snapshot v1 (videos, evaluador, pistas/criterio, nivel ejemplo) quedan documentados; integración segura diferida para no ampliar esquema sin migración controlada.

### Added (iteration 6)
- Sincronización editorial idempotente de videos (`RecursoAudiovisual`) y evaluadores (`ConfiguracionEvaluacion`) en `contenido_editorial --importar` (transaccional, sin publicar/aprobar automáticamente).
- Clave de idempotencia opcional por intento de quiz (`ResultadoEvaluacion.idempotency_key`, restricción única por usuario+quiz+clave, migración 0024).

### Security
- `evaluar_quiz` soporta idempotencia por clave: misma clave+payload devuelve resultado existente; misma clave con payload distinto se rechaza. Compatibilidad con clientes sin clave (guarda ventana corta existente).

### Fixed (iteration 7)
- Importador editorial: nuevos ejemplos/ejercicios se crean como `publicado=False` (pendientes de revisión); videos nuevos como `disponible=False`/pendiente. Reimportación preserva estados de revisión/publicación/verificación existentes (no degrada).
- Asociación de evaluadores: ya no usa título; se resuelve por `clave_contenido` determinista (derivada de `id` editorial estable cuando existe), con fallback legacy inequívoco (lección+orden+título único) o error transaccional si hay ambigüedad.
- Idempotencia de evaluaciones: la guardia de 10s solo aplica a clientes sin clave explícita; claves distintas permiten intentos legítimos aunque el payload sea idéntico. Creación+efectos envueltos en savepoint para recuperación segura ante `IntegrityError` concurrente (sin consulta sobre transacción rota).

### Limitations
- Prueba de concurrencia real de idempotencia se ejecuta solo en motores con concurrencia de escritura real (omitida en SQLite).


### Fixed (academic editorial audit, 2026-12-20)
- Replaced mismatched quiz references for formal validity/soundness, primary sources, analogical reasoning, and software interface contracts with sources that directly address those concepts.
- Added direct logic and source-evaluation references to the critical-thinking lesson; added analogy and software-interface references to the corresponding lessons.
- Qualified the «método Feynman» explanation so the course's four-step routine is not misrepresented as a standardized protocol validated by the cited self-explanation study.
- Softened the statement about uncorrected retrieval errors to avoid implying an inevitable consolidation effect.
- Added an editorial audit documenting evidence, remaining video-review work, evaluator limitations, and publication gates. The quiz remains a draft.

### Added (academic evaluator audit, 2026-12-20)
- Documented the real behavior of all 16 module 0.1 exercises, including the distinction between exact-answer approval and static keyword matches.
- Recorded risks in evaluator authoring validation, boolean coercion, language variants, and missing command-level negative/integration tests.
- Clarified that the static check result `criterios_cumplidos` is not an academic grade or lesson approval; no new publication or completion behavior was enabled.
- Extended the module 0.1 video audit with independent source cross-checks for four links; all eight remain pending direct audiovisual review and unavailable for publication.

### Fixed (academic evaluator contract)
- Strictly validate editorial evaluator types, allowed configuration keys, required values, and boolean flags before import.
- Reject non-boolean `permite_completar_leccion` values instead of coercing arbitrary values with `bool(...)`.
- Revalidate critical evaluator configuration at synchronization time and add negative schema tests.
- Execution of the new Django tests remains pending; no CI result is claimed.

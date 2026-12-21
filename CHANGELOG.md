# Changelog

## [Unreleased] - feat/learning-path-editorial-quality-gate

### Changed
- La publicación de rutas ya no acepta contenido que solo tenga teoría y explicación breve. Cada lección debe superar la estructura académica de esquema 2: objetivos, conocimientos previos, introducción, teoría, explicación, conceptos, aplicaciones, evaluación, ejemplo guiado y ejercicio evaluable.
- La misma validación se reutiliza para snapshots editoriales, paquetes offline y contenido heredado; las versiones históricas de esquema 1 pueden seguir consultándose, pero no habilitan rutas nuevas.
- Antes de publicar la ruta se revalidan el hash, las referencias, el estado y la evidencia de licencia de cada versión editorial publicada; los paquetes offline deben conservar fuentes por lección incluidas en su catálogo firmado.
- La validación se ejecuta al publicar la ruta, sin modificar ni publicar automáticamente el contenido de las lecciones.

### Tests
- Añadida regresión para impedir que contenido legado mínimo habilite una ruta profesional. Ejecución pendiente en CI.


## [Unreleased] - fix/learning-path-immutability-guards

### Fixed
- Se bloquean las actualizaciones y eliminaciones masivas que podían saltarse la inmutabilidad de rutas, versiones y pasos publicados.
- Las matrículas conservan sus invariantes también frente a operaciones masivas; solo se permite el cambio de ruta principal mediante los campos controlados por el servicio.
- El cambio de ruta principal actualiza la marca temporal de las matrículas afectadas.

### Tests
- Añadidas pruebas de regresión para operaciones masivas sobre rutas/versiones publicadas y matrículas. Ejecución pendiente en entorno Django.


## [Unreleased] - feature/learning-path-enrollments

### Added
- Primera base de dominio para especializaciones y cursos independientes: catálogo de rutas, versiones, pasos que referencian recursos canónicos ASCENSO y matrículas por usuario/versión.
- Restricciones para evitar pasos duplicados, referencias múltiples en un paso y más de una ruta principal activa por usuario.
- Puerta editorial de publicación: cada lección incluida debe tener contenido legado completo publicado, versión editorial publicada o pertenecer a un paquete offline activo. Se rechazan pasos que solapen etapas, módulos y lecciones ya incluidas. Las rutas archivadas no se pueden publicar y cada ruta necesita al menos un paso obligatorio.
- Servicios transaccionales para publicar versiones, matricular/reactivar, pausar, cambiar la ruta principal y calcular el avance a partir de `Progreso` sin duplicarlo ni conceder recompensas.
- Administración Django con publicación mediante el servicio de validación editorial y pruebas de integridad, versionado, matrículas y progreso compartido.
- Explorador conectado al catálogo publicado, página de detalle de ruta, matrícula idempotente, pausa/reactivación y cambio de ruta principal. Las acciones se limitan al propietario de la matrícula y conservan versiones históricas.
- El cierre de matrícula permanece reservado: no se marca una ruta como completada hasta resolver la política de reapertura de prerrequisitos (H-03), evitando estados históricos contradictorios.

### Safety
- Los pasos y metadatos de una versión publicada quedan protegidos contra edición/eliminación ordinaria; los cambios curriculares requieren una nueva versión. La administración no permite borrar rutas/versiones ni matrículas para conservar el historial.
- No se cargan ni publican rutas de ejemplo. No se habilita todavía la inscripción desde la interfaz.
- Migración y pruebas añadidas; ejecución pendiente en entorno Django con dependencias.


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


### Added (Frontend curriculum progress, 2026-12-21)
- Added a current coverage report for ASCENSO 3.1 modules 11.1 HTML (21/21), 11.2 Accessibility (8/8), and 11.3 CSS (17/17), all as draft authoring rather than published learning content.
- Recorded the 46 guided examples, 92 exercises, source-reference inventory, human-review gates, and remaining Frontend specialization gaps.
- Documented the academic-authoring manifest check and Django importer dry-run added to CI; publication and route enablement remain blocked pending review and downstream curriculum.


### Updated (ASCENSO stage 11 coverage, 2026-12-21)
- Expanded the Frontend academic coverage report from 46 to 60 authored lessons across all five stage 11 modules: HTML 21/21, Accessibility 8/8, CSS 17/17, Interface Design 8/8, and SEO 6/6.
- Recorded 60 guided examples, 120 exercises, and 183 source-reference entries. All remain draft authoring in open pull requests; none is counted as imported, approved, or published student content.
- Updated the remaining Frontend gaps to focus on JavaScript, TypeScript/React, APIs, testing, architecture, performance, deployment, and later roadmap dependencies.


### Updated (Frontend JavaScript foundation, 2026-12-21)
- Extended draft authoring to ASCENSO 3.1 stage 12 modules 12.1 JavaScript (19/19), 12.2 DOM (9/9), and 12.3 Asynchrony (10/10).
- Combined stage 11 and stage 12.1–12.3 inventory: 98 authored lessons, 98 guided examples, 196 exercises, and 252 source-reference entries across 19 JSON authoring files.
- Recorded CI status precisely: full CI passed on PRs #41, #42, #43, #44, #46, #48, #49, #51, and #52; PR #53 authoring validation passed while its full workflow was still running, and PR #54 validation was pending at the documented cut.
- Remaining ASCENSO stage 12 modules are Web APIs, TypeScript, React, Next.js, and tools/workflow. All new lessons remain draft authoring, not imported, approved, or published student content.


### Updated (Frontend curriculum stage 12 completed, 2026-12-21)
- Completed draft authoring for all eight ASCENSO 3.1 stage 12 modules: JavaScript (19), DOM (9), Asynchrony (10), Web APIs (7), TypeScript (11), React (16), Next.js (10), and Tooling (7), totaling 89/89 lessons.
- Combined stage 11 and stage 12 inventory: 149 authored lessons, 149 guided examples, 298 exercises, and 332 source-reference entries across 28 JSON authoring files.
- Full CI completed successfully on PRs #41, #42, #43, #44, #46, #48, #49, #51, #52, #53, #54, #56, #57, #58, #59, and #60. PR #55 is documentation-only; Windows x64 packaging remains skipped on feature branches.
- Updated remaining Frontend roadmap scope to the mapped ASCENSO foundations, HTTP/APIs, testing/quality, architecture, DevOps/deployment, and professional project stages. All curricular additions remain draft authoring, not imported, approved, or published student content.


### Updated (Frontend curriculum stage 13 completed, 2026-12-21)
- Completed draft authoring for all seven ASCENSO 3.1 stage 13 modules: Web Architecture (13), HTTP in Depth (11), APIs (14), API Consumption (10), Alternative Communication Styles (5), Security (6), and Documentation (4), totaling 63/63 lessons.
- Combined stage 11–13 inventory: 212 authored lessons, 212 guided examples, 424 exercises, and 471 source-reference entries across 40 JSON authoring files.
- Full CI completed successfully on PRs #63–#68. PR #69 was pending and PR #70 was in progress at the report cut; documentation-only PR #62 has no CI run. Windows x64 packaging remains skipped on feature branches.
- Remaining Frontend roadmap work is now focused on the mapped foundations (stages 0 and 2–5), testing/quality (17), architecture (18), DevOps/delivery (19), and the professional project (32). All curricular additions remain draft authoring, not imported, approved, or published student content.


### Updated (Frontend curriculum stage 17 completed, 2026-12-21)
- Completed draft authoring for all nine ASCENSO 3.1 stage 17 modules: foundations (7), functional testing (7), user testing (4), performance testing (8), testing techniques (7), methodologies (4), tools (8), quality analysis (6), and standards/models (10), totaling 61/61 lessons.
- Combined stage 11, 12, 13 and 17 inventory: 273 lessons, 273 guided examples, 546 exercises, and 586 source-reference entries across 49 JSON authoring files.
- CI completed successfully for content PRs #63–#70 and #73–#80. PR #81 was still running at the report cut. PRs #71–#72 are separate requests and are not part of this aggregate CI statement. Windows x64 package remains skipped on feature branches.
- Updated normative references: ISO/IEC 25010:2023 product quality model, ISO/IEC 25019:2023 quality-in-use model, ISO/IEC 25002:2024 model overview, and ISO/IEC/IEEE 12207:2026 lifecycle processes.
- Remaining Frontend roadmap work is focused on ASCENSO foundations (stages 0 and 2–5), architecture (18), operations/delivery (19), and professional project (32). All curricular additions remain draft authoring, not imported, approved, or published student content.

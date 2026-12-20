# Changelog

## [Unreleased] - fix/archived-learning-route-history-access

### Fixed
- Los estudiantes con matrículas existentes pueden consultar el detalle y la versión histórica de una ruta archivada; las rutas archivadas siguen fuera del catálogo público y no admiten nuevas matrículas.
- Una matrícula pausada existente puede reanudarse en su misma versión aunque la ruta se haya archivado; las matrículas completadas conservan acceso de consulta.
- El detalle de una ruta archivada informa de su estado y de que el progreso histórico se conserva.

### Tests
- Añadidas regresiones para acceso con matrícula activa/completada, ocultación para usuarios sin matrícula, bloqueo de nuevas matrículas y reanudación de una matrícula pausada. Ejecución pendiente en CI.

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
- Primera vista funcional de exploración de aprendizaje: acceso a ASCENSO, especializaciones claramente etiquetadas como en diseño/planificadas y búsqueda GET de lecciones con contenido legado publicado, versión editorial activa o paquete offline activo.

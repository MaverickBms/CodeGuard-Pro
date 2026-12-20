# Changelog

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

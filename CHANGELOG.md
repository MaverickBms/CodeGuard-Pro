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

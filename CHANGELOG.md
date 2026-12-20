# Changelog — CodeGuard Pro

## 2026-12-20

### Estado de CI
- Registrado el checkpoint de PR #22: Django, Electron y PyInstaller verdes; Windows x64 en construcción.
- Registrados los bloqueos de PR #24/#26 por diferencias de base y el fallo Windows de preferencias en la rama sin PR #25.

### Evaluación académica
- Preparado PR #26 con 15 preguntas trazables para módulo 0.1, mantenidas en borrador hasta revisión pedagógica/editorial.
- Añadido `quizzes.json` en la ruta predeterminada y corregido el lookup de importación para permitir cargas idempotentes.

### Integración Arcane
- PR #25 fusionado por squash en `feature/arcane-tech-ui` (commit `4403f1e5`): IPC fail-closed por frame, persistencia de tema segura, pruebas negativas y corrección de doble escritura CDP.
- Django 5.2.20 incorporado en la rama feature; PR #22 recibió nuevo head y debe superar CI completa, incluido Windows x64.

### Seguimiento de correcciones
- Añadida migración descriptiva pendiente a PR #24 después de que CI detectara el desajuste de migraciones en main.
- Abierto PR #25 para cerrar la validación IPC por frame y preservar preferencias ante fallo de rename; pruebas negativas incluidas.

### Seguridad de dependencias
- CI detectó 7 CVE en Django 5.2.19 y 2 avisos GHSA en Bleach 6.2.0; versiones correctivas indicadas: 5.2.20 y 6.4.0.
- Preparado PR #24 con actualización de versiones, pendiente de CI.
- Añadido informe `docs/SECURITY_DEPENDENCY_AUDIT_2026-12-20.md`.

### Auditoría académica
- Medida la cobertura de ASCENSO 3.1: 8/1.946 títulos cubiertos (0,41 %), todos del módulo 0.1.
- Documentado que el único quiz JSON es un ejemplo en borrador y que falta el archivo predeterminado `quizzes.json`.
- Añadido `docs/AUDITORIA_COBERTURA_ACADEMICA_1.0.0.md` con fuentes, límites y acciones de cierre.

### Revisión técnica
- Auditado PR #22 y documentados dos hallazgos: validación IPC que puede confiar en la URL del frame principal para un subframe, y fallback de escritura de preferencias que no preserva atomicidad.
- Comentarios inline publicados en PR #22; no se integró ni modificó la rama feature.

### Documentación
- Añadida SRS inicial alineada estructuralmente con ISO/IEC/IEEE 29148, pendiente de aprobación.
- Añadida auditoría de ramas, PRs y CI con evidencia fechada.
- Se evita integrar PR #18 debido a su divergencia y eliminaciones de archivos de producto.
- No se modifica código de producto ni se declaran resueltas limitaciones de release.

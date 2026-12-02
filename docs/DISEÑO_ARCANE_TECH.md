# Arcane Tech UI

## Dirección visual

Arcane Tech es la identidad visual propuesta para CodeGuard Pro: una plataforma de aprendizaje técnico con personalidad de fantasía tecnológica, sin convertir la experiencia en un juego infantil ni perder claridad de herramienta profesional.

## Principios

- Jerarquía minimalista y divulgación progresiva: primero la siguiente acción y el progreso; los detalles secundarios quedan en tarjetas y secciones posteriores.
- Bento UI: indicadores, actividad, estado y módulos se agrupan en superficies independientes.
- Atomic Design: la capa reutiliza los componentes y clases semánticas existentes (cg-metric, cg-surface-panel, cg-workspace-card, cg-btn) en lugar de duplicar comportamiento.
- Dark-mode capable: la capa usa tokens semánticos del tema activo y conserva las doce personalidades ya existentes.
- Accesibilidad: foco visible, objetivos táctiles, diseño responsive y respeto por prefers-reduced-motion.
- Offline-first: no incorpora fuentes, imágenes, scripts ni servicios remotos.

## Implementación

- static/css/arcane-tech.css: capa aditiva de identidad visual, con estilos compartidos para formularios, controles, menús, modales, alertas, tablas y estados.
- templates/base.html: carga de estilos y dock inferior para móvil.
- La navegación móvil expone Inicio, ASCENSO, Mundo y Biblioteca; la barra lateral completa sigue disponible en escritorio.
- ASCENSO mantiene visibles sus estados reales (disponible, bloqueada, completada), dependencias, progreso, módulos y lecciones; el CSS no modifica reglas de desbloqueo ni aprobación.
- The Lost Kingdom conserva el motor Canvas, sus controles, diálogos y validación del servidor; solo se estilizan el HUD, los paneles y los controles táctiles.
- La biblioteca y los laboratorios conservan sus formularios, filtros, paginación y acciones Django.
- Las lecciones priorizan lectura, índice de contenido, ejemplos, ejercicios y envío de evidencias; las evaluaciones resaltan preguntas y opciones sin cambiar su calificación ni validación.
- Las estadísticas y el contenido del panel continúan procediendo de las vistas y modelos Django existentes.
- Se incorporó la migración pendiente `0007_alter_perfilgamificacion_options.py`, detectada por `makemigrations --check`; solo actualiza las opciones descriptivas del modelo y no cambia columnas ni datos.
- La auditoría CI detectó dos vulnerabilidades conocidas en Bleach 6.2.0; se actualizó a 6.4.0 y la auditoría posterior informó que no encontró vulnerabilidades conocidas.

## Sincronización

El workflow .github/workflows/sync-arcane-ui.yml está preparado para fusionar main en feature/arcane-tech-ui cuando se incorpore a la rama principal. La sincronización es merge normal, nunca fuerza el historial. Si aparecen conflictos, se detiene para resolución manual.

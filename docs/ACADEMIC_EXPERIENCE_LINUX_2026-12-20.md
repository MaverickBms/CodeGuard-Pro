# Iteración académica Linux-first (2026-12-20)

Rama: `feature/academic-experience-linux` (base: `feature/arcane-tech-ui` + merge de `content/quiz-modulo-0-1`).

## Problemas encontrados
- La vista de lección no tenía navegación anterior/siguiente ni CTA de continuación, obligando a volver manualmente al índice de etapa.
- El detalle de etapa no mostraba una acción clara para continuar la siguiente lección pendiente ni el conteo de lecciones completadas.
- El formulario de quiz no tenía protección de doble envío en UI (el backend sí valida/persiste).
- El flujo académico depende de contenido/evaluadores cargados; el quiz del módulo 0.1 está en estado borrador (correcto, no publicado).

## Cambios implementados
- `apps/roadmaps/views.py`: cálculo de lección anterior/siguiente y siguiente lección incompleta en `leccion_detalle`; CTA de siguiente lección pendiente y conteo de completadas en `detalle`.
- `templates/roadmaps/leccion.html`: navegación de pie anterior/siguiente/índice de etapa.
- `templates/roadmaps/detalle.html`: bloque "Continuar aprendizaje" con enlace a la siguiente lección pendiente.
- `templates/roadmaps/quiz_detalle.html`: protección simple de doble envío (deshabilita botón al enviar).
- `static/css/lesson-learning.css`: layout responsive para navegación de lección.
- `apps/roadmaps/tests/test_lesson_navigation.py`: pruebas de navegación y CTA.

## Pruebas ejecutadas (Linux/Fedora)
- `python manage.py check` (dev, CODEGUARD_DATA_DIR temporal): OK.
- `python manage.py makemigrations --check --dry-run`: OK (No changes detected).
- `python manage.py test apps.roadmaps.tests.test_lesson_navigation`: 5 OK.
- `python manage.py test apps.roadmaps`: 238 OK.
- `python manage.py test apps.core apps.accounts apps.audit apps.roadmaps apps.tutoring apps.gamification apps.challenges apps.library`: 435 OK.
- `npm run test:electron`: 55 pass.
- `npm run test:mundo`: 8 pass.

## Pendientes / riesgos
- La aceptación Windows quedó aplazada por instrucción explícita (no ejecutar/instalar en Windows).
- El quiz del módulo 0.1 sigue en borrador (`quizzes.json`); requiere revisión editorial antes de publicar.
- La finalización de lecciones depende de evaluadores/criterios configurados; lecciones sin evaluador activo quedan en revisión/pendiente según diseño.
- Faltan más mejoras de UX en dashboard/biblioteca y una revisión visual manual más amplia en navegador.
- No se fusionó a `main` ni se modificó PR #22/#26.

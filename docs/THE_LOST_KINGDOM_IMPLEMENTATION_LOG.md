# Registro de implementación — THE LOST KINGDOM

**Fecha:** 2026-12-01  
**Rama:** `feature/the-lost-kingdom-integration`  
**Base:** `main` — `e5f388765008d3af0d08cf839e1e1a9896fbe690`

## Objetivo de este incremento

Convertir la entrada de Gamificación en el punto de acceso al juego, integrado en la navegación y en el layout habitual de CodeGuard Pro. Se conserva el centro de recompensas/perfil existente y se proporciona un enlace directo desde el juego.

## Implementado en esta rama

- La opción de navegación lateral se presenta como **THE LOST KINGDOM** y dirige a la ruta interna `gamificacion/the-lost-kingdom/`.
- Nueva plantilla Django `templates/gamification/lost_kingdom.html`, integrada con `base.html`.
- Vista de juego Canvas 2D con escenario top-down, cámara, movimiento WASD/flechas, colisiones, NPC Ada y Elyra, diálogo contextual, fragmento coleccionable y paneles Diario/Héroe/Mundo.
- HUD inicial de vida, experiencia y nivel.
- Estilos responsive y compatibles con los tokens generales sin modificar los doce temas de CodeGuard.
- Nuevo modelo `PartidaLostKingdom`, separado del progreso académico.
- Migración aditiva `0004_partida_lost_kingdom.py`.
- Endpoint POST protegido por CSRF y `@requiere_acceso`; limita tamaño del cuerpo, versión de esquema, campos permitidos y rangos numéricos. No acepta ni escribe estado académico, aprobaciones, monedas o inventario.
- Guardado automático durante la exploración y botón de guardado manual.
- Pruebas Django para renderizado de la entrada, persistencia con lista permitida y rechazo de payloads inválidos.

## Archivos creados o modificados

- `apps/gamification/models.py`
- `apps/gamification/views.py`
- `apps/gamification/urls.py`
- `apps/gamification/migrations/0004_partida_lost_kingdom.py`
- `apps/gamification/tests/test_lost_kingdom.py`
- `templates/base.html`
- `templates/gamification/lost_kingdom.html`
- `static/css/lost-kingdom.css`
- `static/js/lost-kingdom.js`

## Verificación

**Pruebas añadidas:** 3 pruebas Django.

**Pruebas ejecutadas en esta sesión:** no fue posible ejecutar Django ni Node dentro del entorno de trabajo remoto de GitHub. La conexión de terminal no pudo resolver `raw.githubusercontent.com`; por tanto no se afirma que los tests pasen. La ejecución local sigue siendo obligatoria antes de fusionar o empaquetar.

Comandos recomendados en el checkout local:
```bash
export CODEGUARD_DATA_DIR="$PWD/data"
./.venv/bin/python manage.py check --settings=config.settings.development
./.venv/bin/python manage.py makemigrations --check --dry-run --settings=config.settings.development
./.venv/bin/python manage.py test apps.gamification.tests.test_lost_kingdom --settings=config.settings.development
node --check static/js/lost-kingdom.js
```

Después de las pruebas, ejecutar la suite completa y verificar la migración con una copia aislada de SQLite. No ejecutar migraciones sobre la base de datos real sin respaldo.

## Limitaciones explícitas

- Este incremento es un prototipo jugable inicial, no el primer capítulo completo.
- El arte del escenario y los personajes se dibuja de forma procedural en Canvas; está identificado como placeholder, no como pixel art final ni spritesheet de producción.
- El mapa actual es una zona piloto compacta; no están implementadas las ocho regiones.
- Combate, enemigos, inventario real, clases, agricultura, economía y fabricación están pendientes.
- El guardado conserva el estado básico permitido de esta slice; no representa todavía el esquema definitivo de partidas.
- El fragmento coleccionable concede experiencia de juego, nunca crédito académico.

## Próximos incrementos

1. Ejecutar y corregir pruebas en un checkout local.
2. Revisar la integración de este PR con los PR #15 y #16 sin fusionarlos a ciegas.
3. Reemplazar el arte procedural por spritesheets originales aprobados.
4. Ampliar Valdoria con interior de vivienda y bosque cercano.
5. Añadir enemigos y combate básico con validación de servidor.
6. Integrar una misión con una lección ASCENSO existente usando IDs reales, sin marcarla como aprobada.
7. Añadir pruebas de recorrido Electron y validación offline.

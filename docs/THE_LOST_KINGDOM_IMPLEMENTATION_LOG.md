# Registro de implementación — THE LOST KINGDOM

**Fecha:** 2026-12-01  
**Rama:** `feature/the-lost-kingdom-integration`  
**PR:** #20  
**Base:** `main`

## Decisión de arquitectura

La primera slice de Canvas (protagonista procedural, dos NPC y una runa) se ha sustituido como motor principal por la arquitectura de mundo ya existente en la rama de referencia `feature/mundo-codeguard` (PR #15). No se mantiene un segundo sistema de partidas.

THE LOST KINGDOM es ahora el nombre visible de la experiencia narrativa. El motor conserva el dominio `apps.gamification.mundo`, sus mapas, misiones, interacciones, inventario y validación de servidor.

## Implementación integrada en esta rama

- La opción lateral **THE LOST KINGDOM** abre `/gamificacion/the-lost-kingdom/` dentro del layout normal de CodeGuard Pro.
- Se reutiliza el motor Canvas 2D modular: modelo puro, mapas, sprites procedurales, movimiento, colisiones, cámara, NPC, diálogos, HUD, controles táctiles, pausa y audio.
- La experiencia piloto contiene Aldea del Método, Biblioteca de la Aldea y Salón de las Leyendas; incluye misiones, minijuegos y transiciones.
- Se utiliza el modelo `EstadoMundo` como única persistencia del mundo. Se elimina el modelo paralelo `PartidaLostKingdom` y su migración.
- El servidor valida posición/región, interacciones, requisitos de misión y respuestas de minijuegos. Las recompensas son idempotentes.
- El estado de juego permanece separado de `apps.roadmaps`: ninguna misión acredita, aprueba ni completa lecciones.
- Se conserva el enlace al perfil/centro de gamificación y al roadmap real.

## Migraciones

- `0004_estado_mundo.py`: crea el estado persistente del mundo.
- `0005_descubrimientos_mundo.py`: añade los descubrimientos del mapa.
- La migración provisional `0004_partida_lost_kingdom.py` se elimina para evitar colisión y duplicidad de modelos.

## Archivos principales

- Dominio: `apps/gamification/mundo.py`
- Persistencia: `apps/gamification/models.py`, migraciones 0004 y 0005
- Vistas y endpoints: `apps/gamification/views.py`, `apps/gamification/urls.py`
- Cliente: `static/js/mundo/{model,world,sprites,game}.js`
- Presentación: `templates/gamification/mundo.html`, `mundo_mapa.html`, `static/css/mundo.css`
- Pruebas: `apps/gamification/tests/test_mundo.py`, `tests/js/mundo/model.test.js`

## Verificación

La rama de referencia PR #15 tiene un CI reportado como exitoso en el commit `a113518` (4 jobs). Esa evidencia no sustituye la validación de PR #20 después del portado.

**Pendiente ejecutar en checkout local de esta rama:**

```bash
export CODEGUARD_DATA_DIR="$PWD/data"
./.venv/bin/python manage.py check --settings=config.settings.development
./.venv/bin/python manage.py makemigrations --check --dry-run --settings=config.settings.development
./.venv/bin/python manage.py test apps.gamification.tests.test_mundo --settings=config.settings.development
npm run test:mundo
node --check static/js/mundo/model.js
node --check static/js/mundo/world.js
node --check static/js/mundo/sprites.js
node --check static/js/mundo/game.js
```

Después debe ejecutarse la suite Django completa, la suite Node completa y una prueba funcional en Electron con perfil aislado. No ejecutar migraciones en la base de datos personal sin copia de seguridad.

## Limitaciones

- El arte actual usa sprites procedurales de Canvas; no son spritesheets finales.
- El alcance sigue siendo una región piloto con interiores; no es todavía un mundo abierto.
- Combate, enemigos, jefes, clases, agricultura, fabricación y economía ampliada siguen pendientes.
- La biblioteca PR #16 contiene manifiestos y estándares de assets, pero no se considera que existan spritesheets finales aprobados.
- La integración curricular futura debe usar identificadores reales de ASCENSO y mantener la separación entre XP RPG y expediente académico.

## Siguiente fase

1. Ejecutar y corregir todas las pruebas en el checkout local.
2. Validar la navegación integrada, persistencia, controles y modo offline en Electron.
3. Mejorar Valdoria con la dirección visual de THE LOST KINGDOM y spritesheets originales validados.
4. Diseñar combate e inventario ampliado sobre el dominio existente, sin crear modelos paralelos.
5. Vincular misiones a contenido ASCENSO real solo como referencia/entrada al estudio; nunca como aprobación automática.


## Actualización de validación — 2026-12-01

- Se corrigió el contexto inválido `runner.temp` en `jobs.django.env`; ahora se usa un directorio temporal explícito de CI.
- GitHub Actions ya crea jobs. El primer run posterior pasó checks de dependencias, sintaxis Python, `manage.py check`, migraciones y el job Electron (11 pruebas IPC y 8 pruebas del modelo JS); el job Django falló durante el descubrimiento porque los labels `apps.core` y otros apuntaban a paquetes namespace sin `__file__`.
- Se cambió el descubrimiento a paquetes concretos `apps.*.tests`, que contienen `__init__.py`. Nuevo run disparado para confirmar la suite completa.
- Se añadió `test_completar_mision_no_modifica_expediente_academico`: compara recuentos de `Progreso`, `CumplimientoCriterio` y `ResultadoEvaluacion` antes y después de completar una misión RPG, y comprueba que la XP se mantiene en `EstadoMundo`.
- La suite Django completa y el nuevo test académico quedan sujetos al resultado del run actual. No se considera validada la GUI Electron ni el offline empaquetado.

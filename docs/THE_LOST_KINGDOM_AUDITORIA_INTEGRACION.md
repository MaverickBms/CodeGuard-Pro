# Auditoría de integración — CodeGuard: The Lost Kingdom

**Fecha:** 2026-12-01  
**Repositorio:** `MaverickBms/CodeGuard-Pro`  
**Ramas inspeccionadas:** `main`, `documentation`, `feature/mundo-codeguard`, `assets/mundo-codeguard-character-library`  
**Estado:** diagnóstico remoto basado en los archivos y metadatos consultados. No equivale a una ejecución local de pruebas.

## 1. Resumen ejecutivo

CodeGuard Pro ya dispone de un prototipo jugable denominado **Mundo CodeGuard**, desarrollado en el PR #15, y de una biblioteca de personajes conceptual en el PR #16. El desarrollo de *The Lost Kingdom* debe continuar sobre esos cimientos, no crear un juego paralelo.

Los PR #15 y #16 están abiertos y sin fusionar. El PR #15 está en borrador, tiene como base `release/1.0.0` y contiene el prototipo de mundo. El PR #16 aporta catálogos y manifiestos de arte, pero no spritesheets aprobados para producción. No se han modificado esos PR durante esta auditoría.

## 2. Arquitectura verificada

| Capa | Implementación existente |
|---|---|
| Aplicación de escritorio | Electron |
| Backend | Django 5.2.19 |
| Persistencia | SQLite |
| Operación | Offline-first; servidor local restringido a loopback |
| Frontend | Plantillas Django, JavaScript local y Canvas 2D |
| Gamificación | `apps.gamification` |
| Currículo | `apps.roadmaps`; ASCENSO 3.1 |
| Pruebas JS | Node test runner |
| Empaquetado | PyInstaller + electron-builder |

### 2.1 Prototipo Mundo CodeGuard (PR #15)

Archivos principales:

- `apps/gamification/mundo.py`: definición de región piloto, interacciones, misiones, validaciones y recompensas.
- `apps/gamification/models.py`: modelo `EstadoMundo`.
- `apps/gamification/views.py` y `urls.py`: vistas y endpoints de estado, interacción y misión.
- `static/js/mundo/game.js`: bucle de juego, entrada, cámara, render, diálogos, HUD, audio y guardado.
- `static/js/mundo/model.js`: utilidades puras de colisión, movimiento, cámara y proximidad.
- `static/js/mundo/world.js`: datos de mapas, tiles, NPC y objetos.
- `static/js/mundo/sprites.js`: pixel art procedural Canvas.
- `templates/gamification/mundo.html` y `static/css/mundo.css`: interfaz y presentación.

La región piloto contiene Aldea del Método, Biblioteca de la Aldea y Salón de las Leyendas; NPC, misiones, minijuegos validados en servidor, transiciones y guardado local. Las recompensas no modifican `Progreso`, evaluaciones ni aprobaciones académicas.

### 2.2 Persistencia y límites actuales

`EstadoMundo` almacena posición, región, dirección, misiones, banderas, inventario, experiencia, descubrimientos, tiempo y preferencia de audio. Parte del estado se guarda en JSONFields. Es suficiente para el prototipo, pero no debe convertirse sin diseño en el almacén definitivo de un RPG con equipamiento, fabricación, agricultura, relaciones, diálogos y múltiples regiones.

El endpoint de guardado descrito en la documentación del prototipo no acepta inventario ni misiones del cliente. Las interacciones se limitan por identificadores y región; los minijuegos se validan en Django y las recompensas usan referencias idempotentes. Estas garantías deben conservarse y ampliarse.

### 2.3 Currículo y gamificación

El sistema académico oficial vive en `apps.roadmaps`. La gamificación vive en `apps.gamification`. No deben fusionarse sus responsabilidades.

El contenido documentado para el perfil limpio contiene 33 etapas, 212 módulos y 1.946 títulos; solo 8 lecciones tienen cuerpo y permanecen en borrador, con 0 aprobadas y 0 publicadas. Los identificadores académicos reales y sus prerrequisitos deben ser la única fuente para vínculos educativos. La misión puede motivar, contextualizar y enlazar una lección; no puede aprobarla.

## 3. Auditoría de ramas y riesgo de integración

| Rama / PR | Estado observado | Decisión de esta auditoría |
|---|---|---|
| `main` | Rama predeterminada del repositorio | No modificar durante la auditoría |
| `documentation` | Rama de documentación | Añadir este informe y el GDD |
| `feature/mundo-codeguard` / PR #15 | Abierto, borrador; base `release/1.0.0` | No sobrescribir ni fusionar unilateralmente |
| `assets/mundo-codeguard-character-library` / PR #16 | Abierto; base `main` | No sobrescribir; usar solo como catálogo conceptual |
| PR #17 | Release 1.0.0, abierto | No modificar |
| PR #18 | Documentación, abierto | Revisar antes de decidir integración |
| PR #19 | Rediseño visual, abierto en borrador | No modificar |

La comparación remota muestra que `feature/mundo-codeguard` y `assets/mundo-codeguard-character-library` no son ramas basadas directamente en el HEAD actual de `main`. El PR #15 se apoya en la línea `release/1.0.0`; no se debe asumir que sus commits pueden incorporarse a `main` sin una integración deliberada y revisión de diferencias. La rama de desarrollo de The Lost Kingdom deberá partir de una base acordada que incluya el código del mundo y las correcciones posteriores de la aplicación, evitando incorporar cambios de release por accidente.

## 4. Evaluación del motor

### Decisión recomendada: conservar Canvas 2D para la siguiente iteración

El prototipo ya tiene un runtime Canvas 2D sin dependencias adicionales, integrado en las plantillas y en el empaquetado Electron. Cambiar ahora a Phaser añadiría una migración de escenas, carga de assets, cámara, input, físicas y pruebas antes de ampliar el contenido.

Por ello:

1. Mantener el runtime Canvas 2D para estabilizar y ampliar la vertical slice.
2. Separar datos, dominio, persistencia y presentación para evitar acoplamiento al canvas.
3. Definir interfaces de escena, mapa, entidad, animación y entrada que permitan evaluar Phaser más adelante.
4. Reabrir la decisión cuando el combate, los mapas grandes, las animaciones y el rendimiento requieran capacidades que el runtime actual no cubra de forma razonable.

Phaser es un candidato técnicamente válido para una futura expansión web/Electron, pero no existe evidencia suficiente para justificar una migración inmediata. No introducir Godot/Unity en el cliente de escritorio actual sin una decisión arquitectónica nueva.

## 5. Dirección de cámara y perspectiva

El prototipo existente es top-down 3/4. Para preservar mapas, colisiones y arte ya realizados, se recomienda mantener top-down 3/4 como perspectiva principal de exploración. La vista lateral puede utilizarse en arenas, encuentros o secuencias específicas si una prueba de jugabilidad demuestra una ventaja clara. No se recomienda mezclar perspectivas dentro de un mismo mapa sin una transición visual y técnica definida.

## 6. Riesgos y salvaguardas

1. **Base de ramas divergente:** integrar el PR #15 directamente en `main` podría introducir cambios de release no revisados.
2. **Persistencia JSON creciente:** la expansión del estado del jugador exige versionado, validación, transacciones y estrategia de recuperación.
3. **Confianza en el cliente:** inventario, moneda, misiones, daño, recompensas y progreso no deben aceptarse como hechos solo porque el renderer los envíe.
4. **Integridad académica:** los endpoints del juego no deben escribir directamente en modelos de progreso, evaluación o aprobación.
5. **Currículo incompleto:** los vínculos educativos deben tolerar lecciones aún no publicadas sin inventar contenido.
6. **Assets conceptuales:** ningún concepto o spritesheet pendiente de validación puede declararse producción.
7. **Offline-first:** no incorporar CDNs, fuentes remotas, telemetría ni dependencias que requieran Internet para jugar.
8. **Seguridad Electron:** conservar context isolation, sandbox, CSP, IPC mínimo y el servidor Django en loopback.

## 7. Plan de ejecución derivado

### Fase 0 — auditoría
- [x] Identificar arquitectura principal y apps relevantes.
- [x] Localizar el prototipo existente y sus PR.
- [x] Consultar documentación de lore, dirección artística, estado funcional, seguridad, contenido y pruebas.
- [x] Evaluar el motor actual frente a Phaser.
- [ ] Reproducir pruebas sobre el HEAD que se seleccione para desarrollo.
- [ ] Revisar el PR #18 y decidir la estrategia de integración de ramas antes de modificar código.

### Fase 1 — GDD
- [x] Registrar la dirección inicial de The Lost Kingdom en `THE_LOST_KINGDOM_GDD.md`.
- [ ] Validar la continuidad del canon con el prototipo Aldea del Método.
- [ ] Cerrar el alcance del primer capítulo y sus criterios de aceptación.

### Fase 2 — arquitectura y prototipo
- [ ] Crear rama de desarrollo a partir de una base de integración verificada.
- [ ] Consolidar el runtime existente sin duplicar el módulo Mundo.
- [ ] Implementar contrato versionado de guardado y recuperación.
- [ ] Implementar una vertical slice verificable con NPC, transición, misión, combate básico y vínculo a una lección real publicada/disponible.
- [ ] Añadir pruebas de backend, modelo JS y recorrido Electron.

### Fases posteriores
Combate, clases, inventario, equipo, misiones, regiones, economía, artesanía, agricultura, fauna, arte final y expansión curricular se incorporarán por incrementos con pruebas independientes.

## 8. Evidencia y límites de esta auditoría

Fuentes inspeccionadas en el repositorio:

- `README.md` en `main`.
- `docs/BRANCHES.md`, `ESTADO_FUNCIONAL_1.0.0.md`, `AUDITORIA_FINAL_1.0.0.md`, `MATRIZ_PRUEBAS_1.0.0.md`, `CONTENIDO_ACADEMICO.md`, `ROADMAP_ASCENSO_INVENTARIO.md`, `SEGURIDAD_1.0.0.md` y `LIMITACIONES_1.0.0.md` en `documentation`.
- `docs/MUNDO_CODEGUARD.md`, `MUNDO_DIRECCION_ARTISTICA.md` y `MUNDO_LORE.md` en `feature/mundo-codeguard`.
- Modelos, servicios, vistas, URLs, runtime JS, plantilla y `package.json` del prototipo.
- Metadatos y cambios de los PR #15 y #16.

Las cifras de pruebas incluidas en los documentos son resultados históricos atribuidos a commits concretos; no se afirma que hayan sido ejecutadas en esta sesión ni que correspondan al HEAD actual de `main`. No se modificó código de la aplicación, migraciones, datos de usuario, ramas de los PR #15/#16 ni configuración de release durante esta auditoría.


## 9. Advertencia de integración documental — PR #18

La revisión de metadatos y archivos del PR #18 (`documentation` → `main`) encontró que permanece abierto y que GitHub lo marca como **no mergeable**. El PR contiene 249 archivos modificados, con aproximadamente 36.352 eliminaciones y 2.845 adiciones. La lista incluye archivos fuente, migraciones, pruebas, configuración, recursos estáticos y plantillas de la aplicación que aparecen como eliminados respecto de `main`.

Esto es coherente con una rama documental que no comparte el árbol completo de la aplicación. **No fusionar PR #18 en su estado actual**: hacerlo podría eliminar gran parte del proyecto. Los documentos nuevos de The Lost Kingdom se han añadido a `documentation` y quedan visibles en ese PR; la integración de documentación con `main` debe hacerse mediante una estrategia selectiva de cherry-pick o PR de solo archivos documentales, no mediante la fusión ciega de la rama completa.

## 10. Base de código para el trabajo de implementación

El HEAD consultado de `main` es `e5f388765008d3af0d08cf839e1e1a9896fbe690`. En ese HEAD, `apps.gamification` contiene perfil, logros, misiones, avatar e inventario, pero todavía no contiene el módulo jugable `mundo.py`, el modelo `EstadoMundo`, las rutas ni los archivos `static/js/mundo/*` descritos por el PR #15. Por ello, el prototipo existe en una rama de PR, pero no está disponible en la rama predeterminada.

La rama de implementación de The Lost Kingdom debe partir del HEAD de `main` y portar de forma selectiva el prototipo Mundo CodeGuard, conciliando sus cambios con las versiones actuales de modelos, vistas, navegación y servicios. No debe asumir que la rama `feature/mundo-codeguard` es una base limpia: incorpora 40 commits respecto de `main` y está un commit por detrás de `main`, con base histórica en `release/1.0.0`.


## 11. Rama de implementación reservada

Se creó `feature/the-lost-kingdom-integration` desde el HEAD de `main` `e5f388765008d3af0d08cf839e1e1a9896fbe690`. Esta rama queda como espacio de trabajo aislado para portar selectivamente el prototipo y ampliar la vertical slice. No se ha modificado `main`, no se han fusionado PRs y todavía no se han aplicado cambios de código a esta rama.

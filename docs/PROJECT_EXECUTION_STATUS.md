## Última consulta de CI (2026-12-20, 16:37 UTC)

- **PR #22 / run `50650835726`:** Django (420 tests), Electron IPC y PyInstaller completados en verde. Windows x64 está construyendo el instalador; la aceptación de instalación aún no ha comenzado.
- **PR #26 / run `50651201158`:** el job Django se detuvo en `pip-audit` al heredar las versiones vulnerables de `main` (Django 5.2.19/Bleach 6.2.0), antes de ejecutar la suite. Electron pasó; empaquetado Linux y Windows seguían en curso. La corrección de dependencias está en PR #24 y también incluida en el head de PR #22.
- **PR #24 / run `50650500124`:** pip-audit y migraciones pasan; Django falla en 2 pruebas/3 errores de contratos UI ausentes en main; Windows acceptance falla porque no aparece `ui-preferences.json` en esta rama que no incorpora PR #25. El candidato PR #22 ya incluye los cambios de PR #25 y es el lugar de verificación integrada.
- No se fusiona a `main` hasta que el candidato combinado complete CI, incluido Windows.


---

## Quiz inicial del módulo 0.1 (2026-12-20)

- Se abrió [PR #26](https://github.com/MaverickBms/CodeGuard-Pro/pull/26) desde `content/quiz-modulo-0-1`.
- Añade el archivo predeterminado `apps/roadmaps/data/quizzes.json` con 15 preguntas originales de selección única que cubren las ocho lecciones del módulo 0.1. Cada pregunta contiene objetivo, lección/concepto, referencia bibliográfica y retroalimentación.
- Estado intencional: `borrador`. No se publica ni se presenta como aprobado; requiere revisión pedagógica/editorial.
- Se añade prueba de estructura y una prueba de importación idempotente. La inspección del importador detectó que la búsqueda de quizzes asociados a módulo incluía `etapa=None`, aunque el alta guarda la etapa del módulo; se corrigió el lookup para usar módulo + versión.
- CI de PR #26 está en curso. El branch parte de `main`, por lo que su suite completa debe repetirse cuando PR #22 haya integrado las composiciones de UI que faltan en main.


---

## Integración de endurecimiento Arcane (2026-12-20)

- PR #25 fue fusionado por squash en `feature/arcane-tech-ui`, commit `4403f1e5b50de6b035f7242ddd89f2b3508d6427`.
- El cambio incorpora: validación IPC estricta por `senderFrame`, fallo cerrado ante frame ausente, pruebas de subframe remoto, preservación del archivo de preferencias si falla rename, prueba de fallo simulado, escritura de tema solo si persiste correctamente, eliminación de doble escritura CDP y Django 5.2.20.
- La suite Django, Electron IPC y PyInstaller pasaron en PR #25. Windows x64 se omitió porque PR #25 apunta a una rama feature; se ejecutará ahora en PR #22.
- PR #22 sigue abierto en borrador. Nuevo head `4403f1e5b50de6b035f7242ddd89f2b3508d6427`; CI PR run `50650835726` está en cola. No integrar hasta que los cuatro jobs del PR #22 estén en verde y se complete revisión visual.
- PR #24 continúa abierto; su corrección de dependencias se solapa con el nuevo head de PR #22. No fusionar ambos sin reconciliar los cambios. Tras la validación del PR #22, cerrar PR #24 como duplicado si la corrección ya está incluida en el candidato integrado.


---

## Resultados CI de correcciones (2026-12-20)

- **PR #24 / run `50650500124`:** `pip-audit` limpio y `makemigrations --check --dry-run` sin cambios pendientes. PyInstaller y Electron IPC en verde. La suite Django ejecutó 420 pruebas y registró 2 fallos + 3 errores en contratos de UI/navegación que esperan los cambios de plantillas y CSS incluidos en PR #22. Windows x64 seguía en ejecución en la última consulta. No fusionar PR #24 aislado mientras la suite de la base no esté verde.
- **PR #25 / run `50650621405`:** Electron IPC y PyInstaller en verde; suite Django en ejecución en la última consulta. Windows se omite en push porque PR #25 apunta a la rama feature, no a `main`; la validación Windows deberá ejecutarse en PR #22 tras integrar el seguimiento.
- PR #25 también actualiza `sendTheme` para no emitir `theme-changed` cuando falla la persistencia. Su head auditado es `36841a7cf9771fdb813a2b18ce34f77580202786`.
- No se fusionó ningún PR. La seguridad de dependencias está corregida en la rama PR #24, pero aún no integrada en `main`.


---

## Seguimiento de PRs de corrección (2026-12-20)

- **PR #24** incorpora versiones corregidas de Django/Bleach y la migración descriptiva `0007_alter_perfilgamificacion_options.py`, que CI había detectado como pendiente. La primera ejecución con solo las versiones nuevas confirmó `pip-audit` limpio y `manage.py check` limpio, pero falló `makemigrations --check` por esa migración. Se añadió al PR; CI del head actualizado sigue pendiente.
- **PR #25** se abrió contra `feature/arcane-tech-ui` para corregir los dos hallazgos del PR #22: el fallback IPC que podía autorizar un subframe remoto usando la URL del frame principal, y el fallback de escritura que borraba la preferencia previa. También se añadió prueba negativa y se eliminó la doble escritura en CDP smoke. CI sigue pendiente.
- No se fusionó ninguno de estos PRs ni se modificó `main` directamente.


---

## Auditoría de dependencias (2026-12-20)

La ejecución CI `50649453860` sobre `main` falló en `pip-audit`: Django 5.2.19 (7 CVE) y Bleach 6.2.0 (2 GHSA). El log indica Django 5.2.20 y Bleach 6.4.0 como versiones correctivas. Se abrió [PR #24](https://github.com/MaverickBms/CodeGuard-Pro/pull/24), rama `fix/security-dependencies-2026-12-20`, con solo esos dos cambios de versiones. CI de esa corrección está pendiente; no se declara resuelto. Informe: `docs/SECURITY_DEPENDENCY_AUDIT_2026-12-20.md`.

La última ejecución CI del PR #23 (`50650246108`) está en curso al momento de esta actualización. La ejecución anterior `50649453860` falló por el estado de dependencias de `main`, no por el contenido documental.


---

## Auditoría de cobertura académica (2026-12-20)

**Base:** `main` @ `2cabe8203dcfcc5ef8f7b327f520dcadfcff446e`.

- Inventario: 33 etapas, 212 módulos, 1.946 títulos.
- El lote `contenido_academico_0_1.json` contiene 8 lecciones, todas coincidentes con títulos del módulo 0.1; cobertura global del inventario: 8/1.946 (0,41 %). Las otras 1.938 no están cubiertas por este lote.
- Las 8 lecciones tienen 8 ejemplos, 16 ejercicios, 16 fuentes y 8 videos registrados. Esta comprobación estructural no certifica la vigencia de las fuentes ni la calidad pedagógica/audiovisual.
- `quizzes_ejemplo.json` contiene un único quiz en borrador con dos preguntas placeholder. No se encontró `quizzes.json`, que es el nombre predeterminado usado por `cargar_quizzes.py`.
- No se infiere el estado de una base de datos instalada: la publicación real requiere consulta de esa DB.
- Informe completo: `docs/AUDITORIA_COBERTURA_ACADEMICA_1.0.0.md`.

**Decisión:** contenido académico global y evaluaciones publicadas siguen siendo brechas de release. Priorizar quiz real de 0.1, aclarar el archivo por defecto del comando de carga y ampliar contenido por lotes con revisión editorial.

---

## Revisión técnica detallada del PR #22 (2026-12-20)

**PR:** https://github.com/MaverickBms/CodeGuard-Pro/pull/22  
**Head auditado:** `c21bc317f416d5eb0fe90e2e7ae8a8ddb2737802`  
**CI auditada:** run `46978311256`, completada el 2026-12-02 con 4/4 jobs exitosos.

### Evidencia CI
- Django checks/test suite: éxito; incluyó consistencia de dependencias, auditoría Python, sintaxis, `manage.py check`, `makemigrations --check`, suite Django y regresión de arranque.
- Windows x64 package: éxito; build y aceptación automatizada de instalación.
- Electron IPC unit tests: éxito; auditoría de dependencias Node, sintaxis y tests Electron.
- PyInstaller build/smoke: éxito.
- La aceptación automatizada Windows no sustituye pruebas en equipos físicos ni validación manual de UI.

### Hallazgos que impiden recomendar integración
1. **IPC — validación de frame (alta prioridad).** En `electron/ipc-security.js`, la función prueba `event.senderFrame.url` y luego `event.sender.getURL()`. Si el mensaje procede de un iframe no confiable, el primer candidato no coincide; el segundo puede devolver la URL confiable del frame principal y autorizar el IPC. Esto debilita el aislamiento por frame. Debe fallar cerrado si el frame emisor existe y no es confiable; no usar `WebContents.getURL()` como sustituto de la URL del frame. Añadir prueba negativa con frame remoto + WebContents local.
2. **Preferencia de tema — integridad (prioridad media).** En `electron/theme-preference.js`, el fallback elimina el archivo de preferencias válido antes de completar el segundo rename. Si el reintento o la escritura directa fallan, o la app se cierra durante la ventana de reemplazo, se puede perder/corromper el valor previo. La ruta alternativa no es atómica, pese al comentario. Preservar/restaurar el original y probar fallos simulados de rename/escritura.

Se publicó una revisión de tipo COMMENT con ambos comentarios inline (review ID `6431251354`). No fue posible enviar REQUEST_CHANGES porque GitHub no permite solicitar cambios en un PR propio. No se ha alterado la rama feature ni se ha integrado el PR.

### Otros aspectos observados
- La migración `0007_alter_perfilgamificacion_options.py` solo cambia opciones descriptivas del modelo, no columnas ni datos.
- El test de humo `scripts/cdp-smoke.js` llama a `codeguardUI.setTheme()`, que a su vez llama a `codeguardAPI.setTheme()`, y luego invoca de nuevo `codeguardAPI.setTheme()`; duplica la escritura. Conviene simplificar el test para ejecutar una sola ruta.
- Los tests nuevos de UI son principalmente pruebas de contrato de texto/CSS. Son útiles como guardas, pero no sustituyen capturas/revisión visual ni navegación real en tamaños objetivo.

### Estado de PR #22
Mantener abierto y no integrar hasta corregir y probar al menos los dos hallazgos inline. Repetir la suite completa en el nuevo head; el run 46978311256 es evidencia histórica del commit auditado, no de commits posteriores.

---

# Auditoría de continuidad — 2026-12-20

## Estado remoto verificado
- Repositorio: `MaverickBms/CodeGuard-Pro`; rama predeterminada `main`, SHA `2cabe8203dcfcc5ef8f7b327f520dcadfcff446e`.
- Ramas visibles: `main`, `documentation`, `feature/arcane-tech-ui`. No aparecen `release/1.0.0` ni `release/1.0.0-final`.
- PR #22: abierto en borrador, `feature/arcane-tech-ui` → `main`, head `c21bc317f416d5eb0fe90e2e7ae8a8ddb2737802`.
- CI run `46978311256`: los cuatro jobs terminaron en éxito: Django checks/tests, Windows x64 package/acceptance automatizada, Electron IPC/model tests y PyInstaller build/smoke. No equivale a aceptación física Windows ni revisión visual manual.
- PR #18: abierto, `documentation` → `main`, GitHub indica no mergeable. Comparación: 20 commits exclusivos y 245 commits detrás. El diff elimina archivos de producto y raíz (workflow CI, módulos Django, tests, README_WINDOWS, LICENSE, .gitignore y otros). **No fusionar PR #18 en su estado actual.**
- GitHub reporta último push el 2026-12-02.

## Decisiones de esta iteración
1. Se conserva PR #18 abierto, sin fusionarlo ni cerrarlo. Requiere reconstruir la rama documental sobre el `main` actual.
2. Se crea `docs/continuity-2026-12-20` desde `main` para mantener cambios exclusivamente documentales.
3. Se incorpora `docs/SRS_1.0.0.md`, borrador alineado estructuralmente con ISO/IEC/IEEE 29148. No declara certificación ni aprobación.
4. No se modifica código de producto, esquema de datos ni comportamiento runtime.
5. No se declaran cerrados contenido académico, quizzes publicados, Windows físico, firma, sincronización remota, sandbox ni macOS/ARM64.

## Acciones siguientes
- Auditar PR #22 en detalle y confirmar aceptación visual, persistencia y migraciones sobre el candidato.
- Construir matriz SRS → requisito → código → prueba → evidencia.
- Auditar cobertura real de lecciones y evaluaciones publicadas en datos y fixtures.
- Mantener el PR documental nuevo separado del PR #18 hasta validar su diff.

---

# Estado de ejecución del proyecto

**Última actualización:** 2026-11-21 (auditoría final)
**Fase:** finalización 1.0.0 — identidad, integridad de progreso, contenido y entrega
**Rama:** `release/1.0.0-final` (base `release/1.0.0`; sin fusionar)
**PR de finalización:** https://github.com/MaverickBms/CodeGuard-Pro/pull/17 (contra `release/1.0.0`; sin fusionar).
**Base:** `main` intacta; PR #15 y #16 fuera de alcance.

> Este documento conserva el historial de ejecución. No sustituye los informes
> anteriores de la rama `documentation` ni el informe final
> [`INFORME_FINAL_1.0.0.md`](INFORME_FINAL_1.0.0.md).

## 0. Auditoría final (21-11-2026)

| Área | Resultado actual |
|---|---|
| Commit de código auditado | `24d04b6` |
| Suite Django | **356 pruebas OK** |
| Electron | **26/26 OK** |
| Migraciones | 2 nuevas aplicadas; `makemigrations --check` sin cambios |
| Rutas smoke | **9 rutas HTTP 200** |
| Responsive | 13 pantallas a 1024/768 px, `BAD=[]` |
| Aprendizaje | Lección completada, intento 100 % y persistencia tras reiniciar |
| Backups | Crear, verificar y restaurar en perfil aislado |
| Dependencias | `pip-audit` sin hallazgos; `npm audit --omit=dev` 0 |
| AppImage actual | `7ca64d4e46787aee17cd839d162c965ba549f4f280809a8ca7d4eac915c28202` |
| Servidor actual | `6080dc8ca8ed731ecdfe38c84e0906eadfce6dd2b6838036911577479ec3d4a5` |
| CI push | `44952905523`, 4/4 jobs verdes sobre `29b836f` |
| CI PR | `44952910842`, verde sobre `29b836f` |
| Windows | CI 4/4 en `29b836f` (`24d04b6`); hardware físico pendiente |

Correcciones de la auditoría: propietario local explícito, fallo cerrado ante
perfiles ambiguos, conservación de etapa aprobada, formularios editoriales sin
pérdida de datos, revisión pedagógica de video separada de la verificación
técnica, CI para ramas release y auditorías de dependencias. Detalle en
[`AUDITORIA_FINAL_1.0.0.md`](AUDITORIA_FINAL_1.0.0.md).

## 0.1. Base previa de la iteración

### Cambios principales

| Área | Cambio |
|---|---|
| Perfil limpio | Propietario local creado una sola vez sin credenciales; las escrituras dejan de fallar |
| Arranque | Verificación idempotente con huella de manifiesto/contenido; 7 consultas frente a ~4.000 |
| Electron | Splash con fases reales, timeout configurable, detección temprana de errores y `server_entry.py` también en desarrollo |
| CSRF | `Referrer-Policy` pasa de `no-referrer` a `same-origin`; los POST de Electron ya no envían `Origin: null` |
| Biblioteca | Módulo nuevo: importación PDF validada, búsqueda, archivo, visor con rangos HTTP y metadatos |
| Conocimiento | Panel de solo lectura con fuentes, versiones, paquetes y sincronización |
| Navegación | Biblioteca y Base de conocimiento activas; un solo acceso activo por página |
| Dev | Waitress + WhiteNoise en desarrollo; recursos estáticos ya no devuelven 404 |
| Pruebas | 349 Django + 26 Electron en la base previa (la auditoría final dejó 356 Django) |

### Artefactos históricos de la base previa

- AppImage anterior: `95816a1c9e874fa6ffb8a70ce890cf558cc2adeb8bae55203a606456fd2039d2`.
- Servidor anterior: `70d428b94ea258ec2e838f37a626435876559c9be3645836e148fbf8ece0e12e`.

Estos hashes ya **no** corresponden al código actual. Los vigentes están en la
sección 0 y en [`MATRIZ_PRUEBAS_1.0.0.md`](MATRIZ_PRUEBAS_1.0.0.md).

### Contenido académico inicial

- 8 lecciones completas del módulo 0.1 en estado **borrador**.
- 1.938 lecciones pendientes; 0 publicadas.
- 8 videos con enlace y metadatos técnicos verificados; 0 con revisión pedagógica aprobada.
- 13 fuentes registradas con uso `solo_referencia`.
- Espacio editorial, cobertura y puerta de calidad del esquema 2.
- Siembra automática idempotente en el primer arranque; no publica.
- Detalle: `docs/CONTENIDO_ACADEMICO.md`.

### Evidencia de la base previa

- Suite Django: **349 pruebas OK** (histórico; la auditoría final tiene 356).
- Electron: **26/26 OK**.
- `pip-audit`: sin vulnerabilidades conocidas.
- `npm audit --omit=dev`: 0 vulnerabilidades de producción.
- Primer arranque empaquetado: **~15,2 s**; segundo: **~1,0 s** de servidor y
  **~2,8 s** con Electron (incluye siembra académica solo en el primero).
- AppImage: 9 rutas 200 con el smoke vigente (roadmap, evaluaciones, evidencias, conocimiento,
  cobertura, editorial y backups), 12 temas, formulario PDF real, visor y
  cierre limpio. El contenido académico y los formularios se validaron en el
  perfil empaquetado.
- Backup/restore: base y `media/` restauradas; estado curricular reutilizado.

### Pendientes que no se declaran terminados

- Contenido académico: 8/1.946 lecciones desarrolladas (borradores); 1.938 pendientes; 0 publicadas.
- Aceptación física Windows.
- Sincronización remota de producción (sin endpoint/claves).
- macOS/ARM64.
- Laboratorios con sandbox, competencias, vigencia y ética.


## 1. Cambios de esta iteración

| Área | Cambio | Archivos |
|---|---|---|
| Persistencia de tema | El tema se guarda en `ui-preferences.json` dentro del perfil, no solo en `localStorage` (ligado al puerto aleatorio) | `electron/theme-preference.js`, `electron/main.js`, `electron/preload.js`, `static/js/codeguard.js`, `static/js/settings.js` |
| Pruebas de tema | 5 pruebas de lectura/escritura atómica y validación de temas | `electron/theme-preference.test.js` |
| Windows | Aceptación automatizada: instalación NSIS, arranque, health, rutas, tema, progreso, cierre, desinstalación y portable | `scripts/windows-acceptance.ps1`, `scripts/cdp-smoke.js`, `scripts/windows-profile-check.py`, `.github/workflows/ci.yml`, `package.json` |
| Responsive | Verificación CDP sin desbordamiento horizontal a 1024 y 768 px | `scripts/cdp-smoke.js` |
| Roadmap | Corregido el proyecto de la etapa 10 (4.739 → 136 caracteres) y el extractor que absorbía la ampliación | `apps/roadmaps/data/ascenso_3_1.json`, `scripts/extraer_ascenso.py` |
| Roadmap | Regresión para evitar que una ampliación vuelva a contaminar un proyecto | `apps/roadmaps/tests/test_roadmaps.py` |
| Documentación | Inventario de las 33 etapas, fuente DOCX/hash y hallazgos editoriales | `docs/ROADMAP_ASCENSO_INVENTARIO.md` |

## 2. Fuente académica

- DOCX localizado en `/home/mvxbms/Descargas/PROYECTO_ASCENSO_Roadmap_Maestro_Consolidado_3_1_2026.docx`.
- SHA-256 `15a9ef38c7284de79eedd1ba10ef33cc50b324c9706836740205778eea4704d3`; coincide con `metadata.sha256_fuente` del JSON.
- No se copió el DOCX al repositorio por contener material del propietario. No se modificó el contenido académico; solo se corrigió la extracción del proyecto de la etapa 10 para que coincida con la frase oficial.
- La etapa 25 no tiene objetivo formal en el DOCX. Se documenta una propuesta sujeta a aprobación; no se publicó.

## 3. Pruebas ejecutadas

| Prueba | Resultado |
|---|---|
| Suite Django (7 apps) | **292 pruebas OK** (histórico; no es la cifra actual) |
| Pruebas Node/Electron | **20/20 OK** |
| `manage.py check` | 0 incidencias |
| `makemigrations --check --dry-run` | Sin cambios |
| `pip-audit -r requirements.txt` | Sin vulnerabilidades conocidas |
| `npm audit --omit=dev` | 0 vulnerabilidades de producción |
| `npm audit` completo | 6 moderadas, solo cadena de build de electron-builder |
| Smoke PyInstaller Linux | Primer arranque, ASCENSO, health, cierre de puerto y sync OK |
| Persistencia de tema (AppImage, dos arranques) | `fantasy` persiste tras reiniciar el paquete |
| E2E AppImage Linux | 9 rutas HTTP 200 con el smoke vigente, 12 temas, responsive, contenido y cierre sin huérfanos |
| Windows CI run `44574923603` y `44576601446` (histórico) | **7/7 fases OK**; sustituido por el run académico `44945721326` sobre `5747ec6` |

### Artefactos Linux (histórico)

- AppImage: `95816a1c9e874fa6ffb8a70ce890cf558cc2adeb8bae55203a606456fd2039d2`.
- Servidor PyInstaller: `70d428b94ea258ec2e838f37a626435876559c9be3645836e148fbf8ece0e12e`.
- **No usar estos hashes para la entrega actual**; ver sección 0.

### Contenido académico inicial

- 8 lecciones completas del módulo 0.1 en estado **borrador**.
- 1.938 lecciones pendientes; 0 publicadas.
- 8 videos con enlace y metadatos técnicos verificados; 0 con revisión pedagógica aprobada.
- 13 fuentes registradas con uso `solo_referencia`.
- Espacio editorial, cobertura y puerta de calidad del esquema 2.
- Siembra automática idempotente en el primer arranque; no publica.
- Detalle: `docs/CONTENIDO_ACADEMICO.md`.

### Evidencia Windows (CI, no hardware físico)

```
[1/7] Instalación silenciosa: CodeGuard Pro Setup 1.0.0.exe
[2/7] Primer arranque, health check y rutas principales
TITLE=Dashboard V14 — CodeGuard Pro
STATUSES={"/":200,"/roadmaps/":200,"/roadmaps/evaluaciones/":200,"/roadmaps/evidencias/":200,"/backups/":200}
THEMES=12
THEME=fantasy
[3/7] Progreso local y reinicio
SEED_OK
THEME=fantasy
PROGRESS=1
[4/7] Desinstalación silenciosa
[5/7] Ejecutable portable: arranque y health check
[6/7] Comprobación de procesos huérfanos
[7/7] Aceptación Windows completada
```

No se ha probado en un equipo Windows físico ni con hardware real. El runner
`windows-latest` valida el ciclo del instalador y del portable, pero no sustituye
la aceptación manual en un equipo limpio.

## 4. Problemas detectados y corregidos

1. **Tema no persistía entre reinicios:** `localStorage` está separado por origen
   `http://127.0.0.1:<puerto>` y el puerto cambia en cada arranque. Corregido con
   preferencia en el perfil y sincronización IPC.
2. **Proyecto de etapa 10 contaminado:** el extractor no cerraba el marcador de
   proyecto al entrar en `Ampliación de profundidad`. Corregido; el JSON conserva
   prerrequisitos y el resto de campos.
3. **Fallo de siembra en Windows CI:** `python scripts/windows-profile-check.py`
   no encontraba `config`; se añadió la raíz del proyecto a `sys.path`.
4. **Instalador NSIS lanzaba la app automáticamente:** se configuró
   `runAfterFinish: false` para una aceptación determinista.

## 5. Riesgos residuales

- `npm audit` reporta 6 avisos moderados en `electron-builder`/`minimatch`
  (herramientas de build, no runtime). `electron-builder` 26.18.0 es la última
  versión y `npm audit fix --force` propone una degradación, no una corrección.
  No se fuerza un override no verificado.
- Etapa 25 sin objetivo formal en la fuente. Requiere decisión editorial.
- 1.946 lecciones son títulos estructurales; no hay cuerpos de lección,
  ejercicios ni quizzes publicados en un perfil limpio.
- Windows validado en CI, no en hardware físico.

## 6. Pendientes

1. Revisar y aprobar el inventario académico; decidir etapa 25 y alcance cursable.
2. Aceptación manual en un equipo Windows limpio (hardware real).
3. Sincronización remota de producción, macOS/ARM64 y contenido académico completo:
   fuera del alcance de este RC.

## 7. Artefactos históricos

- Servidor PyInstaller: `c21ff228b40fab302a8081532e227feb3efe54a16194d19b7bbf667f7e84ea53`.
- AppImage: `3e14314636be75a44665846a0f1a25972352cb847dadbe407d84a9fd11a7f05d`.
- CI push `e4599aa`: run `44576601446`, **4/4 jobs verdes**.
- **Estos artefactos no corresponden al código actual.** Los vigentes están en
  la sección 0 y en [`MATRIZ_PRUEBAS_1.0.0.md`](MATRIZ_PRUEBAS_1.0.0.md).

## 8. Próximos pasos

- Actualizar PR #13 y `documentation` con esta evidencia.
- No fusionar ni crear release/tag sin autorización.

# Especificación de requisitos de software (SRS) — CodeGuard Pro 1.0.0

**Identificador:** CGP-SRS-1.0.0  
**Versión del documento:** 0.1 — línea base de trabajo  
**Fecha:** 2026-12-20  
**Estado:** borrador técnico; requiere revisión y aprobación del propietario  
**Rama de trabajo:** `docs/continuity-2026-12-20`  
**Destino de integración:** `main`  
**Norma de referencia:** ISO/IEC/IEEE 29148 (estructura y prácticas de ingeniería de requisitos). Este documento no declara certificación ni conformidad formal.

## 1. Propósito

Definir de forma trazable los requisitos funcionales, interfaces, calidad, restricciones y criterios de aceptación de CodeGuard Pro 1.0.0. Esta SRS sirve como contrato de alcance para desarrollo, pruebas, auditoría y futuras IAs que continúen el proyecto.

## 2. Alcance del producto

CodeGuard Pro es una plataforma educativa personal de escritorio, local y offline-first. Su propósito es organizar una ruta formativa, presentar contenido y evaluaciones disponibles, registrar progreso verificable, gestionar evidencias y documentos, y ofrecer herramientas locales de apoyo al aprendizaje.

La arquitectura observada en el repositorio combina Python/Django, SQLite y una envoltura de escritorio Electron. El repositorio también contiene módulos y documentación de gamificación/mundo, cuyo alcance de release debe mantenerse separado hasta que se apruebe expresamente.

### 2.1 Objetivos
- Permitir estudiar el contenido local disponible sin depender de servicios remotos.
- Representar ASCENSO 3.1 y sus etapas, módulos y lecciones.
- Registrar progreso y resultados con reglas verificables.
- Mantener trazabilidad editorial de fuentes y versiones.
- Proteger los datos del perfil local y ofrecer copias de seguridad.
- Proporcionar una interfaz accesible, coherente y usable en escritorio.

### 2.2 Fuera de alcance declarado para 1.0.0
- Ejecución de código arbitrario del estudiante en sandbox.
- Sincronización remota de producción mientras no existan endpoint, allowlist y claves configuradas.
- Soporte validado para macOS y ARM64.
- Aceptación física de Windows hasta completar pruebas en equipos reales.
- Publicación automática de contenido académico o aprobación automática de material editorial.
- Servicios generativos remotos obligatorios; la tutoría local depende de Ollama y dispone de fallback documentado.

## 3. Partes interesadas y perfiles

| Actor | Responsabilidad |
|---|---|
| Propietario local | Controla el perfil, configuración, decisiones editoriales y publicación. |
| Estudiante/usuario | Consulta ruta, estudia, realiza ejercicios y evaluaciones, registra evidencias. |
| Revisor editorial | Revisa contenido, fuentes, licencias y material audiovisual antes de aprobar/publicar. |
| Mantenedor | Desarrolla, prueba, empaqueta, documenta y audita el producto. |
| Servicio local Ollama | Proveedor opcional de inferencia para tutoría; no es requisito para abrir el producto. |

No se presupone que todos los roles tengan una interfaz completa en 1.0.0. Las capacidades disponibles deben contrastarse con `docs/ESTADO_FUNCIONAL_1.0.0.md` y `docs/LIMITACIONES_1.0.0.md`.

## 4. Entorno operativo y arquitectura

- Sistema de escritorio con navegador Chromium integrado mediante Electron.
- Backend Django servido localmente y enlazado a loopback (`127.0.0.1`).
- Persistencia principal SQLite en el perfil local.
- Archivos del usuario almacenados en el área de datos de la aplicación.
- Distribución Linux disponible; Windows dispone de automatización CI, pero la aceptación física sigue pendiente.
- Operación offline-first; recursos remotos (por ejemplo, videos) pueden requerir Internet y no deben bloquear el estudio del contenido local.

Los detalles de despliegue y seguridad se especifican en `docs/SEGURIDAD_1.0.0.md`, `README.md` y `README_WINDOWS.md`.

## 5. Requisitos funcionales

Los identificadores son estables para trazabilidad. Prioridad: **M** = indispensable para 1.0.0; **S** = importante/condicionada; **F** = futura o fuera de alcance. El estado debe actualizarse solo con evidencia.

| ID | Requisito | Prioridad | Verificación / evidencia |
|---|---|---:|---|
| FR-001 | El sistema DEBE iniciar la aplicación de escritorio y el servicio local sin requerir conexión a Internet para el flujo principal. | M | Smoke de arranque, health check y rutas locales. |
| FR-002 | El sistema DEBE enlazar el servidor local exclusivamente a loopback. | M | Configuración y prueba de binding. |
| FR-003 | El sistema DEBE instalar/verificar ASCENSO 3.1 y exponer las 33 etapas curriculares. | M | Pruebas de carga idempotente y navegación. |
| FR-004 | El usuario DEBE poder consultar etapas, módulos, lecciones, prerrequisitos y criterios disponibles. | M | Pruebas de vistas y rutas. |
| FR-005 | El sistema DEBE distinguir contenido pendiente, borrador, en revisión, aprobado y publicado; no debe presentar borradores como publicados. | M | Pruebas editoriales y de presentación. |
| FR-006 | El sistema DEBE permitir estudiar contenido local disponible y representar Markdown de forma segura. | M | Pruebas de renderizado/sanitización y acceso offline. |
| FR-007 | El sistema DEBE registrar ejercicios y evidencias de progreso según reglas explícitas; no debe completar etapas sin cumplir criterios configurados. | M | Pruebas de progreso, desbloqueo e integridad. |
| FR-008 | El sistema DEBE presentar únicamente evaluaciones publicadas al usuario final y registrar/calificar intentos según su configuración. | M | Pruebas de evaluación y estados editoriales. |
| FR-009 | El sistema DEBE conservar resultados, intentos y progreso tras reiniciar la aplicación. | M | Prueba de persistencia en perfil aislado. |
| FR-010 | El sistema DEBE permitir importar, consultar, buscar y archivar documentos PDF locales con validación de archivo. | M | Pruebas de biblioteca y visor. |
| FR-011 | El sistema DEBE ofrecer copias de seguridad y restauración verificable de datos y archivos del perfil. | M | Pruebas de backup/restore. |
| FR-012 | El sistema DEBE ofrecer temas visuales persistentes y respetar preferencias de movimiento reducido. | S | Pruebas de tema y revisión visual. |
| FR-013 | El sistema DEBE ofrecer tutoría local opcional mediante Ollama y comunicar claramente cuándo se usa el fallback. | S | Pruebas con y sin servicio local. |
| FR-014 | El sistema DEBE permitir administrar versiones y fuentes de contenido mediante un flujo editorial auditable. | M | Pruebas de snapshots, revisión, aprobación y publicación. |
| FR-015 | El sistema DEBE registrar eventos relevantes de auditoría para operaciones sensibles/editoriales. | M | Pruebas de auditoría. |
| FR-016 | El sistema DEBE evitar elevar automáticamente una cuenta ordinaria a propietaria o administradora. | M | Pruebas de identidad y perfiles ambiguos. |
| FR-017 | El sistema DEBE fallar de forma segura ante perfiles ambiguos o configuraciones incompletas de identidad. | M | Pruebas de fallo cerrado. |
| FR-018 | El sistema DEBE mantener la sincronización remota deshabilitada/fallida de forma segura si no existe configuración de producción autorizada. | M | Pruebas de configuración ausente y documentación. |
| FR-019 | El sistema PUEDE abrir enlaces HTTPS de recursos audiovisuales en el navegador externo sin hacerlos requisito para estudiar offline. | S | Prueba IPC/allowlist y revisión de enlaces. |
| FR-020 | El sistema DEBE limpiar procesos, listeners y recursos de interfaz al cerrar o cambiar de vista cuando aplique. | M | Pruebas Electron/JS y smoke de cierre. |

## 6. Requisitos de interfaz externa

### 6.1 Interfaz de usuario
- La interfaz debe comunicar claramente navegación, estado, acciones primarias y resultados.
- Los controles interactivos deben ser operables por teclado, mostrar foco visible y tener nombres accesibles.
- La jerarquía visual debe ser coherente entre panel, roadmap, lecciones, evaluaciones, biblioteca y preferencias.
- La interfaz debe adaptarse a resoluciones de escritorio y no producir desbordamiento horizontal en los tamaños de aceptación documentados.
- Las animaciones deben respetar `prefers-reduced-motion`.

### 6.2 Interfaz de software
- Django expone las rutas HTTP locales consumidas por la interfaz.
- Electron integra el ciclo de vida del escritorio y las capacidades de sistema mediante IPC restringido.
- SQLite es la persistencia local principal.
- Ollama es una integración opcional local; su indisponibilidad no debe impedir abrir el producto.
- La sincronización remota no se considera activa mientras falten los parámetros de despliegue.

### 6.3 Interfaz de hardware
No se exige hardware especializado. La aceptación en Windows físico requiere validar al menos dos equipos Windows 10/11 x64, además de CI.

## 7. Requisitos no funcionales

| ID | Requisito | Criterio |
|---|---|---|
| NFR-001 | Seguridad local | Servidor loopback, CSP, IPC restringido, aislamiento Electron y validación de entradas. |
| NFR-002 | Privacidad | No transmitir progreso, intentos, código ni datos personales sin una decisión explícita y una arquitectura aprobada. |
| NFR-003 | Disponibilidad offline | Arranque, contenido local y progreso deben funcionar sin Internet, salvo recursos externos claramente identificados. |
| NFR-004 | Integridad | Las operaciones críticas de progreso, evaluación y backup deben ser transaccionales y verificables. |
| NFR-005 | Mantenibilidad | Código, decisiones, pruebas y limitaciones deben estar documentados y trazables. |
| NFR-006 | Accesibilidad | Foco visible, teclado, semántica accesible, contraste documentado y movimiento reducido. |
| NFR-007 | Rendimiento | El arranque y las vistas principales deben medirse en entornos representativos; no declarar objetivos sin evidencia. |
| NFR-008 | Compatibilidad | Linux validado según matriz de release; Windows sujeto a aceptación física; macOS/ARM64 fuera de alcance. |
| NFR-009 | Recuperabilidad | Backup debe poder verificarse y restaurarse en perfil aislado sin pérdida silenciosa. |
| NFR-010 | Calidad | Todo cambio backend debe superar pruebas relevantes, `manage.py check` y `makemigrations --check --dry-run`. |

## 8. Datos y reglas de negocio

- El progreso debe derivarse de evidencias y criterios configurados, no de navegación o acciones visuales aisladas.
- Los estados editoriales deben ser explícitos y auditables.
- La siembra inicial de contenido debe ser idempotente y no publicar material.
- El sistema no debe inventar objetivos curriculares cuando la fuente maestra no los define.
- Las respuestas abiertas que requieren juicio humano no deben autoaprobarse.
- Los documentos PDF pertenecen al perfil local y deben estar incluidos en el mecanismo de backup.
- Las acciones administrativas/editoriales deben requerir la identidad/permiso previsto por el diseño; no inferir propietario por ser la primera cuenta disponible.

## 9. Restricciones y supuestos

1. El roadmap ASCENSO es la fuente curricular maestra; los cambios de contenido requieren trazabilidad.
2. El entorno objetivo inicial es escritorio local.
3. No hay infraestructura de sincronización remota de producción configurada.
4. Los instaladores no se consideran firmados si no existe certificado de firma configurado.
5. El acceso local por el mismo usuario del sistema operativo no constituye una frontera de seguridad contra ese mismo usuario.
6. El documento describe requisitos de 1.0.0 y no convierte funcionalidades futuras en compromisos de release.

## 10. Criterios globales de aceptación

La versión no debe declararse lista para distribución oficial hasta que:
- Los requisitos M tengan evidencia de prueba y estado actualizado.
- CI relevante esté verde sobre los commits candidatos.
- Migraciones estén sincronizadas y no haya cambios de esquema pendientes.
- Las pruebas de seguridad y dependencias estén documentadas con fecha y commit.
- El contenido que se presente como publicado haya pasado revisión editorial y pedagógica aplicable.
- Se complete aceptación Windows física o se retire explícitamente Windows del alcance de distribución.
- Las limitaciones de sincronización, firma, sandbox y plataformas estén visibles en documentación de usuario.
- Exista una matriz de trazabilidad requisito → implementación → prueba → evidencia.

## 11. Trazabilidad y gestión de cambios

| Artefacto | Función |
|---|---|
| `docs/ESTADO_FUNCIONAL_1.0.0.md` | Estado de capacidades implementadas. |
| `docs/LIMITACIONES_1.0.0.md` | Límites y exclusiones explícitas. |
| `docs/MATRIZ_PRUEBAS_1.0.0.md` | Evidencia de verificación. |
| `docs/SEGURIDAD_1.0.0.md` | Controles y límites de seguridad. |
| `docs/PROJECT_EXECUTION_STATUS.md` | Bitácora de ejecución y estado vigente. |
| `docs/BRANCHES.md` | Política de ramas y flujo de integración. |
| `CHANGELOG.md` | Historial de cambios. |

Todo cambio de requisito debe incluir motivo, impacto, decisión, versión afectada y pruebas necesarias. Los requisitos no deben marcarse como satisfechos por inferencia; se requiere evidencia reproducible.

## 12. Riesgos abiertos

- Cobertura de contenido académico insuficiente frente al catálogo total.
- Evaluaciones publicadas insuficientes para una ruta curricular completa.
- Validación física Windows pendiente.
- Firma de instaladores no configurada.
- Sincronización de producción no configurada.
- Revisión pedagógica y legal de recursos editoriales pendiente.
- Ausencia de sandbox para ejecución de código.
- Diferencias entre ramas y documentación histórica que deben reconciliarse antes de release.

## 13. Aprobación

| Rol | Nombre | Estado | Fecha |
|---|---|---|---|
| Propietario del producto | Pendiente | No aprobado | — |
| Responsable técnico | Pendiente | No aprobado | — |
| Revisión de calidad | Pendiente | No aprobado | — |

**Nota:** este borrador establece una línea base inicial para revisión. No sustituye la aprobación del propietario ni una auditoría formal de conformidad normativa.

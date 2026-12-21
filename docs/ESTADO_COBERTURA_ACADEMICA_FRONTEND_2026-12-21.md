# Estado de cobertura académica: piloto Frontend Developer

**Corte:** 2026-12-21  
**Estado:** authoring curricular en ramas draft; no habilita publicación ni declara lista la especialización.  
**Manifiesto:** `apps/roadmaps/data/ascenso_3_1.json` (ASCENSO 3.1).  
**Rama de auditoría:** `docs/frontend-pilot-readiness`.

## 1. Resumen ejecutivo

Se completó el authoring estructurado de las etapas 11 y 12 de ASCENSO 3.1:

| Etapa | Área | Lecciones del manifiesto | Lecciones con authoring | Estado |
|---|---|---:|---:|---|
| 11 | HTML, accesibilidad, CSS, diseño de interfaces y SEO | 60 | 60 | Authoring completo |
| 12 | JavaScript, DOM, asincronía, Web APIs, TypeScript, React, Next.js y herramientas | 89 | 89 | Authoring completo |
| **Total** | | **149** | **149** | **Authoring completo** |

El inventario verificado en el árbol de trabajo contiene 28 archivos de authoring académico (12 para etapa 11 y 16 para etapa 12), además del manifiesto. La revisión estructural encontró correspondencia exacta entre los títulos de estos módulos y el manifiesto, sin títulos faltantes, extras ni duplicados. Las 149 lecciones contienen un ejemplo guiado y dos ejercicios cada una: **149 ejemplos y 298 ejercicios**.

Este estado significa que existe authoring estructurado en ramas de trabajo. No significa que las lecciones estén importadas, aprobadas, publicadas, disponibles para estudiantes ni que la ruta profesional esté lista.

## 2. Cobertura de la etapa 11

| Módulo | Área | Lecciones |
|---|---|---:|
| 11.1 | HTML | 21 |
| 11.2 | Accesibilidad | 8 |
| 11.3 | CSS | 17 |
| 11.4 | Diseño de interfaces | 8 |
| 11.5 | SEO | 6 |
| **Total** | | **60** |

Archivos:

- `contenido_academico_11_1.json`
- `contenido_academico_11_1_document_structure.json`
- `contenido_academico_11_1_forms.json`
- `contenido_academico_11_1_semantic_regions.json`
- `contenido_academico_11_1_media_graphics.json`
- `contenido_academico_11_2_accessibility.json`
- `contenido_academico_11_3_css_foundations.json`
- `contenido_academico_11_3_css_layout.json`
- `contenido_academico_11_3_css_states_tokens.json`
- `contenido_academico_11_3_css_responsive_motion.json`
- `contenido_academico_11_4_interface_design.json`
- `contenido_academico_11_5_seo.json`

La cobertura abarca estructura HTML, semántica, formularios, medios y gráficos, WCAG/ARIA, teclado, contraste, lectores de pantalla, fundamentos y layout CSS, responsive design, movimiento, sistemas de diseño y SEO técnico introductorio.

## 3. Cobertura de la etapa 12

| Módulo | Área | Lecciones |
|---|---|---:|
| 12.1 | JavaScript | 19 |
| 12.2 | DOM | 9 |
| 12.3 | Asincronía | 10 |
| 12.4 | Web APIs | 7 |
| 12.5 | TypeScript | 11 |
| 12.6 | React | 16 |
| 12.7 | Next.js | 10 |
| 12.8 | Herramientas | 7 |
| **Total** | | **89** |

Archivos:

- `contenido_academico_12_1_js_core.json`
- `contenido_academico_12_1_js_data.json`
- `contenido_academico_12_1_js_runtime_modules.json`
- `contenido_academico_12_2_dom_foundations.json`
- `contenido_academico_12_2_dom_forms.json`
- `contenido_academico_12_3_async_basics.json`
- `contenido_academico_12_3_async_runtime.json`
- `contenido_academico_12_4_web_apis.json`
- `contenido_academico_12_5_typescript_core.json`
- `contenido_academico_12_5_typescript_advanced.json`
- `contenido_academico_12_6_react_core.json`
- `contenido_academico_12_6_react_hooks_forms_routing.json`
- `contenido_academico_12_6_react_architecture.json`
- `contenido_academico_12_7_next_core.json`
- `contenido_academico_12_7_next_rendering_deploy.json`
- `contenido_academico_12_8_tooling.json`

La secuencia cubre JavaScript y módulos, DOM y formularios, asincronía y event loop, Web APIs, TypeScript, React y Hooks, Next.js App Router, rendering/data fetching, autenticación, metadatos, despliegue y herramientas de desarrollo.

### 3.1. Entregas recientes

- **PR #59 — Next.js App Router y despliegue:** 10 lecciones del módulo 12.7. Rama `content/frontend-nextjs-rendering-data`, base `content/frontend-react-architecture`. [Abrir PR #59](https://github.com/MaverickBms/CodeGuard-Pro/pull/59).
- **PR #60 — Herramientas frontend:** 7 lecciones del módulo 12.8. Rama `content/frontend-tooling`, base `content/frontend-nextjs-rendering-data`. [Abrir PR #60](https://github.com/MaverickBms/CodeGuard-Pro/pull/60).

Ambos PR se crearon en borrador y permanecen sin fusionar. El PR #60 depende del contenido incorporado por la rama/PR #59. No se debe afirmar que sus checks CI están aprobados hasta revisar las ejecuciones asociadas a los commits finales.

## 4. Validación editorial y límites

En la auditoría estructural de los archivos de etapas 11 y 12 se verificó:

- Los títulos coinciden con las lecciones declaradas en los módulos correspondientes del manifiesto ASCENSO 3.1.
- No hay títulos faltantes, extras ni duplicados en los lotes inspeccionados.
- Los lotes incluyen los campos académicos requeridos y longitudes de contenido por encima de los mínimos del chequeo editorial usado en la revisión.
- Cada lección incluye un ejemplo guiado, dos ejercicios y referencias HTTPS.
- Los ejercicios de código con `codigo_contiene` solo comprueban fragmentos de texto; no prueban ejecución, corrección, seguridad, accesibilidad ni comprensión. Deben mantener `permite_completar_leccion=false` y requerir revisión humana.
- Las referencias son atribuciones editoriales, no una auditoría de disponibilidad de URLs ni una revisión jurídica de licencias.
- Los vídeos no se dan por cubiertos. Solo deben añadirse tras verificar directamente idioma, vigencia, contenido y correspondencia exacta con la lección.

La revisión aquí documentada es estática/estructural. No sustituye el dry-run del importador ni las pruebas CI de cada commit final, la revisión humana técnica/pedagógica ni la aprobación editorial.

## 5. Brechas del piloto Frontend: hallazgo principal

La matriz de rutas propone como candidato Frontend las etapas 0, 2–5, 11–13, 17–19 y 32. La cobertura actual de etapas 11 y 12 es un avance considerable, pero **no basta para publicar la especialización**.

La inspección recursiva del árbol de la rama `content/frontend-tooling` encontró:

| Bloque de la ruta candidata | Estado de authoring en esa rama | Consecuencia |
|---|---|---|
| Etapa 0 | Solo está el archivo del módulo 0.1 | Falta auditar/desarrollar el resto de módulos de preparación, herramientas e investigación |
| Etapas 2–5 | No hay lotes `contenido_academico_*.json` de estas etapas en el árbol inspeccionado | No contabilizar sus títulos del manifiesto como contenido académico desarrollado |
| Etapas 11–12 | 149/149 lecciones | Authoring estructural completo; pendiente aprobación/publicación |
| Etapa 13 — HTTP/APIs | No hay lotes de authoring de etapa 13 en el árbol inspeccionado | Brecha crítica: consumo de APIs, HTTP, autenticación, CORS y seguridad web |
| Etapa 17 — Testing | No hay lotes de authoring de etapa 17 | Brecha crítica: unit, integración, E2E, accesibilidad y pruebas de API |
| Etapa 18 — Arquitectura | No hay lotes de authoring de etapa 18 | Brecha: diseño de componentes, arquitectura, patrones y documentación |
| Etapa 19 — DevOps/CI/CD | No hay lotes de authoring de etapa 19 | Brecha: build, pipelines, secretos, hosting, despliegue y rollback |
| Etapa 32 — Proyecto profesional | No hay lotes de authoring de etapa 32 | Brecha de salida: proyecto integrador, demo, documentación y portafolio |

La ausencia indicada se refiere al árbol de la rama auditada, no a que el manifiesto carezca de esos temas ni a que no puedan existir otros trabajos fuera de esa rama. Antes de crear lotes nuevos, se debe comprobar si hay authoring previo en otras ramas para evitar duplicar trabajo.

## 6. Orden recomendado para cerrar la ruta Frontend

1. **Auditar y completar 0, 2–5:** fundamentos de aprendizaje, pensamiento computacional, programación, POO, Git y terminal. Reutilizar contenido aprobado si existe; no copiar títulos sin material.
2. **Desarrollar etapa 13:** HTTP, requests/responses, REST, JSON, Fetch, estados de red, CORS, cookies, tokens, autenticación/autorización y seguridad del navegador. Dar prioridad a los módulos 13.1–13.4 y 13.6.
3. **Desarrollar etapa 17:** Vitest/Jest, Testing Library, Playwright, unit/integration/E2E, pruebas de API, accesibilidad y regresión.
4. **Desarrollar etapa 18 enfocada a frontend:** arquitectura de componentes, separación de responsabilidades, estado, diseño de sistemas, documentación y decisiones arquitectónicas.
5. **Desarrollar etapa 19 enfocada a entrega frontend:** build reproducible, CI, gestión de secretos, hosting/CDN, variables de entorno, despliegue, observabilidad y rollback.
6. **Diseñar etapa 32 como proyecto integrador:** aplicación accesible y responsive, integración API, autenticación segura, pruebas automatizadas, despliegue real, README, documentación técnica y demo.
7. Ejecutar validadores de manifiesto, dry-run de importación, CI y revisión humana; publicar solo después de superar todos los gates.

No es necesario incluir cada tema de etapas 18 y 19 si no aporta a la competencia Frontend; la ruta debe seleccionar pasos y prerrequisitos explícitos sin convertir etapas completas en relleno.

## 7. Salvaguardas de publicación

- No cambiar el manifiesto ASCENSO para simular cobertura.
- No crear rutas profesionales publicadas hasta que todos sus pasos obligatorios estén aprobados y disponibles.
- No convertir el porcentaje de authoring en progreso del estudiante.
- No permitir que ejercicios de coincidencia de texto aprueben competencias.
- Mantener fuentes y licencias revisables, versiones de frameworks fijadas y referencias actualizadas.
- Reutilizar recursos compartidos mediante identificadores canónicos y evitar duplicar contenido entre ASCENSO y especializaciones.
- Mantener la ruta ASCENSO integral como alternativa independiente a las especializaciones.

## 8. Decisión

**La etapa 11 y la etapa 12 están completas a nivel de authoring estructural (149 lecciones), pero el piloto Frontend todavía no está listo para publicación.** Las brechas más importantes son fundamentos transversales de etapas 0 y 2–5, HTTP/APIs (13), testing (17), arquitectura (18), CI/CD/despliegue (19) y el proyecto profesional (32).

La siguiente entrega curricular de mayor impacto debe abordar la etapa 13 y la etapa 17, tras revisar ramas previas para recuperar cualquier trabajo existente. No crear una especialización publicada hasta que las brechas estén cerradas y validadas.

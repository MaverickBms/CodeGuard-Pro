# Estado de cobertura académica: piloto Frontend Developer

**Corte:** 2026-12-21  
**Estado:** authoring curricular en ramas de trabajo; no habilita publicación ni declara lista la especialización.  
**Manifiesto:** `apps/roadmaps/data/ascenso_3_1.json` (ASCENSO 3.1).

## 1. Resumen ejecutivo

Se completó el authoring estructurado de los cinco módulos de la etapa 11 que sirven como base inicial de Frontend:

| Módulo ASCENSO | Lecciones del manifiesto | Lecciones con authoring | Estado del authoring |
|---|---:|---:|---|
| 11.1 HTML | 21 | 21 | Completo |
| 11.2 Accesibilidad | 8 | 8 | Completo |
| 11.3 CSS | 17 | 17 | Completo |
| 11.4 Diseño de interfaces | 8 | 8 | Completo |
| 11.5 SEO | 6 | 6 | Completo |
| **Total** | **60** | **60** | **Completo** |

Las 60 lecciones están distribuidas en lotes JSON versionados. Cada una incluye objetivos, prerrequisitos, introducción, teoría técnica, explicación sencilla, conceptos, aplicaciones, errores frecuentes, evaluación, un ejemplo guiado, dos ejercicios y fuentes HTTPS de referencia.

El inventario de estos tres módulos contiene **60 ejemplos guiados, 120 ejercicios y 183 entradas de fuentes**. Las entradas de fuentes no representan 146 documentos independientes ni una revisión legal; son referencias atribuidas dentro de las lecciones.

## 2. Archivos de authoring

### HTML — módulo 11.1

- `contenido_academico_11_1.json`
- `contenido_academico_11_1_forms.json`
- `contenido_academico_11_1_document_structure.json`
- `contenido_academico_11_1_semantic_regions.json`
- `contenido_academico_11_1_media_graphics.json`

Cobertura: estructura del documento, semántica, encabezados, formularios, inputs, select, textarea, tablas, multimedia, SVG y Canvas.

### Accesibilidad — módulo 11.2

- `contenido_academico_11_2_accessibility.json`

Cobertura: WCAG 2.2, ARIA, navegación por teclado, etiquetas accesibles, contraste, lectores de pantalla, formularios accesibles y aplicación de HTML semántico.

### CSS — módulo 11.3

- `contenido_academico_11_3_css_foundations.json`
- `contenido_academico_11_3_css_layout.json`
- `contenido_academico_11_3_css_states_tokens.json`
- `contenido_academico_11_3_css_responsive_motion.json`

Cobertura: selectores, cascada, especificidad, herencia, modelo de caja, display, position, Flexbox, Grid, pseudoclases, pseudoelementos, variables, media queries, responsive design, animaciones, transiciones y transformaciones.

### Diseño de interfaces — módulo 11.4

- `contenido_academico_11_4_interface_design.json`

Cobertura: jerarquía visual, espaciado, tipografía, layouts, componentes, Design Systems, consistencia visual y Mobile-first.

### SEO — módulo 11.5

- `contenido_academico_11_5_seo.json`

Cobertura: metadatos, títulos, descripciones, estructura semántica, rastreo/indexación y datos estructurados introductorios.


## 2.1. Etapa 12 — JavaScript, DOM, asincronía y stack frontend

Se completó el authoring de los ocho módulos de la etapa 12:

| Módulo ASCENSO | Lecciones del manifiesto | Lecciones con authoring | Estado |
|---|---:|---:|---|
| 12.1 JavaScript | 19 | 19 | Completo |
| 12.2 DOM | 9 | 9 | Completo |
| 12.3 Asincronía | 10 | 10 | Completo |
| 12.4 Web APIs | 7 | 7 | Completo |
| 12.5 TypeScript | 11 | 11 | Completo |
| 12.6 React | 16 | 16 | Completo |
| 12.7 Next.js | 10 | 10 | Completo |
| 12.8 Herramientas | 7 | 7 | Completo |
| **Total etapa 12** | **89** | **89** | **Completo** |

Archivos adicionales:

- contenido_academico_12_1_js_core.json
- contenido_academico_12_1_js_data.json
- contenido_academico_12_1_js_runtime_modules.json
- contenido_academico_12_2_dom_foundations.json
- contenido_academico_12_2_dom_forms.json
- contenido_academico_12_3_async_basics.json
- contenido_academico_12_3_async_runtime.json
- contenido_academico_12_4_web_apis.json
- contenido_academico_12_5_typescript_core.json
- contenido_academico_12_5_typescript_advanced.json
- contenido_academico_12_6_react_core.json
- contenido_academico_12_6_react_hooks_forms_routing.json
- contenido_academico_12_6_react_architecture.json
- contenido_academico_12_7_next_core.json
- contenido_academico_12_7_next_rendering_deploy.json
- contenido_academico_12_8_tooling.json

Cobertura: JavaScript moderno, DOM, eventos, formularios, asincronía, APIs del navegador, almacenamiento y archivos, TypeScript, React, Hooks, routing, Next.js App Router, Server/Client Components, renderizado, autenticación, metadata, despliegue, npm/pnpm, Vite, ESLint, Prettier, Tailwind y React DevTools.

## 2.2. Inventario combinado de authoring

En los 28 archivos de las etapas 11 y 12 hay **149 lecciones, 149 ejemplos guiados, 298 ejercicios y 332 entradas de fuentes**. Las 183 entradas de fuentes de la etapa 11 y las 149 de la etapa 12 son referencias atribuidas, no documentos únicos ni una revisión legal de licencias.

## 3. Calidad y límites de evaluación

- Los títulos de las 149 lecciones se cotejaron con el manifiesto ASCENSO 3.1; no hay títulos duplicados ni faltantes dentro de estos módulos.
- Se verificaron los campos obligatorios y los mínimos de longitud académica definidos por el proyecto.
- Cada lección contiene al menos una fuente HTTPS, un ejemplo guiado y dos ejercicios.
- Las preguntas de respuesta exacta se reservan para conceptos cerrados.
- Los ejercicios de código usan `codigo_contiene` solo como comprobación superficial de fragmentos y tienen `permite_completar_leccion=false`. No se consideran prueba de corrección, semántica, accesibilidad, seguridad ni competencia profesional.
- La revisión humana técnica, pedagógica, de accesibilidad y de fuentes sigue siendo obligatoria antes de aprobar o publicar.
- No se incorporaron vídeos en estos lotes: no se debe asociar un vídeo a una lección sin comprobar directamente idioma, contenido, vigencia y correspondencia pedagógica.

## 4. Validación automatizada incorporada

Se añadió `scripts/validate-academic-authoring.py`, que recorre los archivos `contenido_academico_*.json` y comprueba que cada lección existe exactamente en el manifiesto, sin duplicados entre lotes.

El workflow `.github/workflows/ci.yml` ejecuta además:

1. El chequeo de correspondencia con el manifiesto.
2. `python manage.py cargar_contenido_academico --ruta <archivo> --dry-run` para cada lote.
3. La suite Django, las comprobaciones de migraciones, auditorías de dependencias, pruebas Electron y empaquetado Linux.

Las ejecuciones completas de los PR #41, #42, #43, #44, #46, #48, #49, #51, #52, #53, #54, #56, #57, #58, #59 y #60 finalizaron correctamente. El PR #55 es una actualización documental y no tiene una ejecución CI asociada. En los PR #56–#60 finalizaron correctamente los trabajos Django, Electron y PyInstaller/smoke; el paquete Windows x64 se omitió en ramas de trabajo y queda reservado para la validación de integración/release. Cada lote debe pasar su propia ejecución CI; una validación anterior no sustituye la del commit más reciente.

El modo `--dry-run` valida el contrato del importador sin escribir en la base de datos, crear versiones ni publicar contenido.

## 5. Estado de integración y publicación

Los lotes están propuestos mediante PR draft dependientes, desde el PR #36 hasta el PR #60. **No se han fusionado en `main` ni se han publicado las lecciones para estudiantes.** Los PR permanecen abiertos mientras se revisan y se ejecutan sus validaciones.

El authoring estructurado no equivale a contenido importado, aprobado o publicado. Para estas 149 lecciones nuevas, el estado sigue siendo authoring en ramas de trabajo. No se debe contabilizar como progreso disponible para estudiantes ni como cobertura publicada.

## 6. Qué falta para una especialización Frontend profesional

Completar las etapas 11 y 12 es un hito importante, pero no habilita por sí solo la ruta Frontend Developer. El mapeo curricular inicial también contempla fundamentos (etapas 0, 2–5), HTTP/APIs (13), testing/calidad (17), arquitectura (18), operación y entrega (19) y proyecto profesional (32). Continúan pendientes, entre otros:

- Auditar y producir los pasos concretos de las etapas 0 y 2–5 que se incluyan en la ruta; la etapa 0 tiene authoring parcial, no una cobertura completa.
- Desarrollar el subconjunto pertinente de HTTP, APIs, consumo, seguridad y documentación de la etapa 13.
- Testing unitario, integración y E2E, pruebas reales de accesibilidad, compatibilidad entre navegadores y rendimiento web (etapa 17).
- Arquitectura frontend, diseño de componentes a escala, requerimientos, diagramas y patrones pertinentes (etapa 18).
- CI/CD, despliegue, hosting, observabilidad y operación (etapa 19).
- Proyecto frontend publicado, documentado, probado y revisado dentro de la etapa 32.
- Proyectos integradores, rúbricas prácticas y revisión humana de los 149 ejemplos/298 ejercicios; las coincidencias de fragmentos no certifican competencia.
- Curación de videos por lección: idioma, vigencia, autoría y correspondencia exacta con el objetivo pedagógico.

La ruta solo podrá publicarse cuando sus pasos obligatorios tengan contenido aprobado, evaluación válida, fuentes y licencias revisadas, dependencias coherentes y proyectos verificables. ASCENSO integral permanece intacto; las especializaciones deben reutilizar competencias compartidas sin fingir equivalencias entre tecnologías distintas.

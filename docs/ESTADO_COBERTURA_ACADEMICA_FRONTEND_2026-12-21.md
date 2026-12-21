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


## 2.1. Etapa 12 — JavaScript, DOM y asincronía

Se completó el authoring de los tres primeros módulos de la etapa 12:

| Módulo ASCENSO | Lecciones del manifiesto | Lecciones con authoring | Estado |
|---|---:|---:|---|
| 12.1 JavaScript | 19 | 19 | Completo |
| 12.2 DOM | 9 | 9 | Completo |
| 12.3 Asincronía | 10 | 10 | Completo |
| **Subtotal etapa 12** | **38** | **38** | **Completo** |

Archivos adicionales:

- `contenido_academico_12_1_js_core.json`
- `contenido_academico_12_1_js_data.json`
- `contenido_academico_12_1_js_runtime_modules.json`
- `contenido_academico_12_2_dom_foundations.json`
- `contenido_academico_12_2_dom_forms.json`
- `contenido_academico_12_3_async_basics.json`
- `contenido_academico_12_3_async_runtime.json`

Cobertura: variables, tipos, operadores, condicionales, bucles, funciones, objetos, arrays, strings, destructuring, spread/rest, scope, closures, hoisting, prototipos, this, ES6+, módulos ES, DOM, selección/manipulación, eventos, listeners, delegación, formularios, validación, callbacks, promesas, async/await, event loop, microtareas, tareas, manejo de errores y condiciones de carrera.

## 2.2. Inventario combinado de authoring

En los 19 archivos de etapa 11 y módulos 12.1–12.3 hay **98 lecciones, 98 ejemplos guiados, 196 ejercicios y 252 entradas de fuentes**. Son entradas de referencia atribuidas, no 252 documentos únicos ni una revisión legal de licencias.

## 3. Calidad y límites de evaluación

- Los títulos de las 98 lecciones se cotejaron con el manifiesto ASCENSO 3.1; no hay títulos duplicados ni faltantes dentro de estos módulos.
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

Las ejecuciones completas de los PR #41, #42, #43, #44, #46, #48, #49, #51 y #52 finalizaron correctamente. El PR #53 seguía en ejecución en el último corte, aunque su paso de validación de authoring ya había pasado; el PR #54 también seguía en ejecución y su validación estaba pendiente. Cada nuevo lote debe pasar su propia ejecución CI; una validación anterior no sustituye la del commit más reciente. Las ramas de trabajo no ejecutan el paquete Windows x64, reservado para la validación de integración/release.

El modo `--dry-run` valida el contrato del importador sin escribir en la base de datos, crear versiones ni publicar contenido.

## 5. Estado de integración y publicación

Los lotes están propuestos mediante PR draft dependientes, desde el PR #36 hasta el PR #54. **No se han fusionado en `main` ni se han publicado las lecciones para estudiantes.** Los PR permanecen abiertos mientras se revisan y se ejecutan sus validaciones.

El authoring estructurado no equivale a contenido importado, aprobado o publicado. Para estas 98 lecciones nuevas, el estado sigue siendo authoring en ramas de trabajo. No se debe contabilizar como progreso disponible para estudiantes ni como cobertura publicada.

## 6. Qué falta para una especialización Frontend profesional

Completar los cinco módulos de la etapa 11 y los tres primeros de la etapa 12 es un hito importante, pero no habilita por sí solo la ruta Frontend Developer. Continúan pendientes, entre otros:

- Módulos 12.4 (Web APIs), 12.5 (TypeScript), 12.6 (React), 12.7 (Next.js) y 12.8 (herramientas y flujo de trabajo).
- TypeScript y React con secuencia pedagógica correcta.
- HTTP, APIs, seguridad del lado cliente y estados de red.
- Testing unitario, integración y E2E.
- Arquitectura de frontend, rendimiento y observabilidad.
- CI/CD, despliegue, documentación y proyecto final de portafolio.

La ruta solo podrá publicarse cuando sus pasos obligatorios tengan contenido aprobado, evaluación válida, fuentes y licencias revisadas, dependencias coherentes y proyectos verificables. ASCENSO integral permanece intacto; las especializaciones deben reutilizar competencias compartidas sin fingir equivalencias entre tecnologías distintas.

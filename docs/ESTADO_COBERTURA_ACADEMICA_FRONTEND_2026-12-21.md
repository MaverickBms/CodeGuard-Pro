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

El inventario de estos tres módulos contiene **60 ejemplos guiados, 120 ejercicios y 184 entradas de fuentes**. Las entradas de fuentes no representan 146 documentos independientes ni una revisión legal; son referencias atribuidas dentro de las lecciones.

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

## 3. Calidad y límites de evaluación

- Los títulos de las 60 lecciones se cotejaron con el manifiesto ASCENSO 3.1; no hay títulos duplicados ni faltantes dentro de estos módulos.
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

La ejecución completa del PR #41 finalizó correctamente. El paso de validación de authoring también finalizó correctamente en ejecuciones posteriores de los lotes HTML, accesibilidad y CSS. Cada nuevo lote debe seguir pasando su propia ejecución CI; una validación anterior no sustituye la del commit más reciente.

El modo `--dry-run` valida el contrato del importador sin escribir en la base de datos, crear versiones ni publicar contenido.

## 5. Estado de integración y publicación

Los lotes están propuestos mediante PR draft dependientes, desde el PR #36 hasta el PR #49. **No se han fusionado en `main` ni se han publicado las lecciones para estudiantes.** Los PR permanecen abiertos mientras se revisan y se ejecutan sus validaciones.

El authoring estructurado no equivale a contenido importado, aprobado o publicado. Para estas 60 lecciones nuevas, el estado sigue siendo authoring en ramas de trabajo. No se debe contabilizar como progreso disponible para estudiantes ni como cobertura publicada.

## 6. Qué falta para una especialización Frontend profesional

Completar HTML, Accesibilidad, CSS, Diseño de interfaces y SEO es un hito importante, pero no habilita por sí solo la ruta Frontend Developer. Continúan pendientes, entre otros:

- JavaScript moderno, DOM, eventos, módulos, asincronía y depuración.
- TypeScript y React con secuencia pedagógica correcta.
- HTTP, APIs, seguridad del lado cliente y estados de red.
- Testing unitario, integración y E2E.
- Arquitectura de frontend, rendimiento y observabilidad.
- CI/CD, despliegue, documentación y proyecto final de portafolio.
- JavaScript moderno, DOM, eventos, módulos, asincronía y depuración; además de las dependencias seleccionadas de las etapas posteriores del itinerario.

La ruta solo podrá publicarse cuando sus pasos obligatorios tengan contenido aprobado, evaluación válida, fuentes y licencias revisadas, dependencias coherentes y proyectos verificables. ASCENSO integral permanece intacto; las especializaciones deben reutilizar competencias compartidas sin fingir equivalencias entre tecnologías distintas.

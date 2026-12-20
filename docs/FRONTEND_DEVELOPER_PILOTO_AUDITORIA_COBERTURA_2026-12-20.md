# Auditoría de preparación curricular: piloto Frontend Developer

**Fecha:** 2026-12-20  
**Estado:** diagnóstico y plan de producción; no habilita ni publica una ruta.  
**Rama de referencia curricular:** `feat/learning-path-editorial-quality-gate`  
**Fuente curricular:** `apps/roadmaps/data/ascenso_3_1.json`  
**Alcance:** auditoría de la ruta candidata Frontend y sus dependencias académicas.

## 1. Decisión ejecutiva

**Frontend Developer es un buen primer piloto, pero no está listo para publicarse.** La relación temática de ASCENSO con Frontend es alta; la disponibilidad editorial real es muy baja.

El mapeo preliminar selecciona las etapas 0, 2–5, 11–13, 17–19 y 32. En el manifiesto actual esas etapas contienen:

| Etapa | Módulos | Lecciones curriculares | Situación de contenido |
|---|---:|---:|---|
| 0. Preparación y método | 4 | 30 | Solo 8 lecciones del módulo 0.1 tienen authoring; 22 sin desarrollar |
| 2. Pensamiento computacional | 5 | 39 | Sin authoring localizado |
| 3. Programación con Java | 6 | 48 | Sin authoring localizado |
| 4. POO y paradigmas | 5 | 33 | Sin authoring localizado |
| 5. Git, terminal y modularidad | 4 | 42 | Sin authoring localizado |
| 11. HTML y CSS | 5 | 60 | Sin authoring localizado |
| 12. JavaScript, TypeScript y frameworks | 8 | 89 | Sin authoring localizado |
| 13. Internet, HTTP y APIs | 7 | 63 | Sin authoring localizado |
| 17. Testing y calidad | 9 | 61 | Sin authoring localizado |
| 18. Arquitectura y diseño | 9 | 100 | Sin authoring localizado |
| 19. DevOps y despliegue | 9 | 67 | Sin authoring localizado |
| 32. Proyecto y portafolio | 6 | 54 | Sin authoring localizado |
| **Total** | **77** | **686** | **8 de 686 con authoring; 0 publicadas** |

La cifra de 686 representa los títulos de lecciones de las etapas candidatas completas, no 686 lecciones que deban incluirse obligatoriamente en Frontend. El itinerario final debe seleccionar módulos y lecciones pertinentes; no debe convertir cada etapa en un bloque obligatorio.

La única fuente authoring localizada es `apps/roadmaps/data/contenido_academico_0_1.json`: contiene 8 lecciones, todas del módulo 0.1. El documento de cobertura registra 1.946 lecciones curriculares, 8 desarrolladas, 8 en borrador, 0 en revisión, 0 aprobadas y 0 publicadas. No se encontró otro lote authoring de las etapas candidatas en el árbol inspeccionado.

## 2. Qué está realmente desarrollado

Las ocho lecciones existentes son:

1. Aprendizaje activo.
2. Pensamiento crítico.
3. Método Feynman.
4. Repetición espaciada.
5. Práctica deliberada.
6. Resolución de problemas.
7. Descomposición de problemas complejos.
8. Aprendizaje basado en proyectos.

Cada una contiene objetivos, conocimientos previos, introducción, teoría, explicación sencilla, conceptos, aplicaciones, errores frecuentes, evaluación, un ejemplo, dos ejercicios, fuentes y un vídeo.

Limitaciones verificadas en la auditoría editorial:

- Los ocho snapshots están en borrador; el quiz del módulo 0.1 también permanece en borrador.
- Cada lección tiene un ejercicio de respuesta exacta y otro basado en `codigo_contiene`. La coincidencia literal no demuestra calidad semántica, razonamiento ni dominio profesional.
- La rúbrica para respuestas abiertas es una propuesta documental; no equivale a un flujo de revisión humana persistente.
- Los ocho vídeos tienen metadatos técnicos comprobados, pero 0/8 cuentan con revisión pedagógica completa aprobada.
- Las fuentes están registradas para referencia y atribución. La clasificación inicial de licencias no equivale a una revisión legal independiente.
- El authoring de módulo usa `schema_version: 1`; no debe confundirse con el esquema del snapshot importable ni con la puerta de calidad de las rutas. El flujo de adaptación/importación debe conservar sus contratos y no publicar automáticamente.

Conclusión: las ocho lecciones sirven como lote piloto para validar el flujo editorial, no como contenido profesional listo para estudiantes ni como evidencia de cobertura Frontend.

## 3. Decisión curricular: no imponer Java como prerrequisito de Frontend

ASCENSO 3.1 define Java como primer lenguaje principal en la etapa 3. Es una decisión válida para el recorrido general de ASCENSO, pero no debe convertirse automáticamente en un requisito completo de una especialización Frontend.

Recomendación:

- Mantener ASCENSO integral intacto y sin bifurcaciones destructivas.
- Reutilizar competencias transferibles de lógica, algoritmos, variables, control de flujo, funciones, estructuras de datos y depuración.
- En la especialización Frontend, enseñar esas competencias directamente con JavaScript y ejercicios del navegador.
- No exigir el recorrido completo de sintaxis, JVM, archivos, excepciones y APIs de Java para poder comenzar HTML/CSS/JavaScript.
- Tratar POO clásica y UML como fundamentos de ingeniería complementarios; priorizar en Frontend objetos JavaScript, módulos, composición, estado, componentes y separación de responsabilidades.
- Si el estudiante ya completó etapas de Java en ASCENSO, reconocer el progreso compartido sin volver a pedir la misma competencia; el progreso no debe fingir que Java equivale a dominar JavaScript.

Esto evita dos extremos: duplicar fundamentos y crear una ruta Frontend innecesariamente larga por herencia del itinerario Java.

## 4. Composición propuesta del piloto

La ruta debe construirse con pasos de tipo lección o módulo concretos, no incluyendo automáticamente etapas enteras. Los módulos indicados a continuación son candidatos para el primer mapa; el editor debe seleccionar lecciones individuales cuando un módulo mezcle contenidos de distinto alcance.

| Bloque | Fuente ASCENSO | Inclusión propuesta | Observaciones |
|---|---|---|---|
| Método y autonomía | 0.1–0.4 | Núcleo breve | Investigación, documentación, herramientas, terminal y depuración. Las 8 lecciones de 0.1 son útiles transversalmente, pero siguen sin aprobarse. |
| Pensamiento computacional | 2.1–2.3 | Núcleo selectivo | Descomposición, abstracción, lógica, algoritmos, condiciones e iteraciones. Matemática discreta avanzada no debe bloquear el inicio. |
| Fundamentos de programación | 3.1–3.4 | Competencias equivalentes en JavaScript, no curso Java obligatorio | Variables, tipos, operadores, control de flujo, funciones, arrays, objetos y manejo de datos deben aprenderse en el lenguaje de la ruta. |
| Diseño de software | 4.1–4.4 | Complemento progresivo | Priorizar composición, cohesión, acoplamiento, responsabilidades y módulos; no exigir toda la taxonomía de UML/POO antes de construir interfaces. |
| Herramientas profesionales | 5.1–5.4 | Núcleo | Git, GitHub, terminal, ramas, PR, revisión, paquetes, módulos y dependencias. |
| Web semántica y estilos | 11.1–11.5 | Núcleo | HTML semántico, formularios, accesibilidad, CSS, layouts adaptables, diseño de interfaces y SEO básico. |
| JavaScript y UI | 12.1–12.4 | Núcleo | Lenguaje, DOM, eventos, formularios, asincronía, Fetch y Web APIs. |
| Tipado y framework | 12.5–12.6 | Núcleo después de JavaScript | TypeScript y React. No introducir hooks ni framework antes de comprender JavaScript, DOM, módulos y estado. |
| Framework avanzado y tooling | 12.7–12.8 | Extensión / segundo tramo | Next.js y herramientas. Separar conceptos generales de funciones específicas de versiones concretas. |
| Web y servicios | 13.1–13.4, 13.6–13.7 | Núcleo selectivo | Cliente-servidor, HTTP, JSON, REST, Fetch, errores, autenticación, CORS, cookies, tokens y documentación. No exigir GraphQL/gRPC/WebSockets para el primer hito. |
| Calidad | 17.1–17.3, 17.5–17.8 | Núcleo | Pruebas unitarias, integración, E2E, accesibilidad, fixtures, mocks, linters y cobertura. JUnit/Mockito son ejemplos Java, no requisitos Frontend. |
| Rendimiento | 17.4 | Núcleo avanzado | Métricas, carga, latencia, cuellos de botella, rendimiento de navegador y Core Web Vitals con criterios verificables. |
| Diseño y arquitectura | 18.1, 18.3–18.5, 18.7 | Selección aplicada | Requisitos, documentación, ADR, componentes, diseño modular y arquitectura de frontend. Los 23 patrones GoF no son una lista obligatoria para principiantes. |
| Entrega | 19.1–19.5 | Núcleo de salida | Build, hosting, HTTPS, variables/secretos, CI, pruebas automatizadas, despliegue y rollback. Kubernetes/Terraform/cloud profundo son extensiones. |
| Proyecto y empleabilidad | 32.1, 32.2, 32.5, 32.6 | Núcleo | Portafolio, proyecto de interfaz, colaboración, revisión de código, demo, documentación y entrevistas. Evitar hacer obligatorios proyectos de infraestructura o seguridad ajenos al perfil. |

### Secuencia de hitos recomendada

1. **Web estática accesible:** sitio multipágina semántico, responsive, con formularios accesibles y diseño coherente.
2. **JavaScript en navegador:** interacción DOM, validación, estado local, eventos y persistencia adecuada.
3. **Aplicación con servicios:** consumo de API, estados de carga/error/vacío, manejo seguro de datos y autenticación explicada con límites claros.
4. **Aplicación React + TypeScript:** componentes, props, estado, efectos, formularios, rutas, tipado y manejo de errores.
5. **Calidad profesional:** pruebas unitarias, integración, E2E, accesibilidad y rendimiento.
6. **Entrega y portafolio:** CI, despliegue reproducible, documentación, demo y revisión final.

Cada hito necesita un proyecto incremental. El proyecto final debe integrar los anteriores y tener requisitos, criterios de aceptación, pruebas, revisión de accesibilidad, medición de rendimiento y despliegue; no basta con una lista de tecnologías vistas.

## 5. Brechas de contenido que hay que cubrir explícitamente

El manifiesto ya nombra muchos temas, pero varios necesitan desarrollo más específico para que el estudiante pueda demostrar competencias reales.

### P0 — Bloqueantes de fundamentos

- Estructura HTML semántica, landmarks, encabezados, enlaces, imágenes, tablas y formularios con etiquetas y mensajes de error.
- CSS moderno: cascade/layers, especificidad, box model, flujo, Flexbox, Grid, responsive design, tipografía, custom properties y organización.
- JavaScript moderno: tipos, coerción, scope, funciones, arrays/objetos, módulos, errores, DOM y eventos.
- Depuración con DevTools: breakpoints, inspección de red, consola, almacenamiento y reproducción de defectos.
- Accesibilidad práctica: teclado, foco visible, orden de foco, nombres accesibles, contraste, zoom/reflow, lectores de pantalla y formularios. La teoría WCAG debe aterrizarse en pruebas observables; no basta con explicar ARIA.
- Diseño adaptable y compatibilidad: viewport, unidades relativas, breakpoints basados en contenido, imágenes responsivas y pruebas en tamaños y navegadores distintos.

### P1 — Bloqueantes para una aplicación interactiva

- Asincronía, promesas, async/await, cancelación, estados de petición, errores, timeout y condiciones de carrera.
- Fetch, HTTP, JSON, status codes, headers, CORS y políticas de caché.
- TypeScript: inferencia, tipos estructurales, narrowing, unions, generics, tipos de eventos, props y estado React; no enseñar tipos como decoración.
- React: composición, renderizado, estado, efectos, formularios, contexto, rutas, accesibilidad de componentes y límites de error.
- Seguridad del lado cliente: XSS reflejado/almacenado/DOM, sinks seguros, manejo de contenido no confiable, cookies/tokens y límites de confiar en el cliente.
- Pruebas: unitarias, integración y E2E; estrategia de fixtures, selectores resilientes, assertions, mocks y ejecución en CI.

### P2 — Diferenciadores profesionales

- Rendimiento real: carga inicial, imágenes, fuentes, JavaScript, división de código, medición de Core Web Vitals y perfilado.
- Arquitectura de componentes: API de componentes, variantes, composición, estado local/compartido, accesibilidad, diseño de sistemas y documentación.
- SEO técnico, metadatos, navegación, enlaces, indexación y renderizado.
- Observabilidad frontend y diagnóstico de errores de producción, sin exponer datos sensibles.
- Despliegue, configuración por entorno, secretos fuera del bundle, HTTPS, caché, rollback y automatización.
- Colaboración: revisión de código, issues, PR, decisiones de diseño, documentación y comunicación técnica.

## 6. Puerta editorial y evaluación: requisitos para cada lección

No crear lecciones como glosarios o artículos largos. Cada lección nueva debe incluir:

1. 2–5 objetivos medibles y observables.
2. Prerrequisitos explícitos y vocabulario nuevo definido.
3. Introducción basada en un problema real.
4. Explicación técnica precisa, con versiones y límites cuando aplique.
5. Explicación accesible sin sacrificar exactitud.
6. Ejemplos guiados paso a paso, con código ejecutable y salida/resultado esperado.
7. Errores frecuentes y cómo diagnosticarlos.
8. Ejercicio práctico con entradas, restricciones, criterios y solución de referencia.
9. Evaluación alineada con los objetivos, con feedback explicativo.
10. Fuentes primarias/oficiales que respalden cada afirmación técnica relevante.
11. Recursos audiovisuales opcionales, solo si su contenido se verifica y aporta a objetivos concretos.
12. Revisión técnica, pedagógica, accesible y de licencias antes de aprobar/publicar.

Reglas de evaluación:

- `respuesta_exacta` puede evaluar una respuesta cerrada, no una competencia abierta.
- `codigo_contiene` solo acredita presencia de texto; no debe aprobar código, accesibilidad, diseño, razonamiento o seguridad.
- Los ejercicios abiertos necesitan rúbricas con dimensiones observables y revisión humana hasta que exista un evaluador semántico validado y auditable.
- Los proyectos requieren pruebas reproducibles y revisión de criterios, no aprobación por palabras clave.
- La puntuación automática nunca debe sustituir revisión humana en criterios que requieren juicio.

La puerta de publicación técnica del PR #33 exige snapshots de esquema 2, campos académicos ampliados, ejemplo guiado, ejercicio evaluable, referencias activas y evidencias coherentes de licencia. Superar esa puerta es necesario, pero no sustituye la revisión humana de exactitud, actualidad, accesibilidad y calidad didáctica.

## 7. Modelo de producción y control de alcance

Producir en lotes pequeños y revisables, no generar 686 documentos de una vez.

| Lote | Alcance | Criterio de salida |
|---|---|---|
| F0 | Auditar y cerrar módulo 0.1; completar 0.2–0.4 solo si son necesarios para la ruta | Fuentes corregidas, evaluadores honestos, vídeos revisados, snapshots v2 y revisión humana |
| F1 | HTML semántico, CSS, responsive y accesibilidad | Proyecto web estático que supere pruebas manuales y automatizadas básicas |
| F2 | JavaScript, DOM, eventos, formularios y depuración | Aplicación interactiva sin framework, con ejercicios ejecutables |
| F3 | Asincronía, APIs y seguridad del cliente | Aplicación consumiendo una API con estados y controles de seguridad demostrables |
| F4 | TypeScript y React | Aplicación tipada, componentes accesibles y pruebas |
| F5 | Testing, rendimiento y arquitectura | Suite automatizada, informe de accesibilidad y mediciones reproducibles |
| F6 | CI/CD, despliegue y portafolio | Proyecto final publicado, documentado, revisado y reproducible |

Para cada lote: generar authoring → validar estructura → verificar fuentes → revisión técnica → revisión pedagógica → revisión de accesibilidad → importar como borrador → revisión editorial → aprobación → publicación explícita. La importación no debe publicar ni aprobar automáticamente.

El inventario de contenidos debe distinguir al menos: sin authoring, authoring existente, importado como borrador, en revisión, aprobado, publicado y retirado. El porcentaje de cobertura curricular no debe contar títulos ni borradores como contenido disponible.

## 8. Criterios para habilitar la ruta Frontend

No crear ni publicar la ruta hasta cumplir todo lo siguiente:

- [ ] Mapa final de pasos explícitos a nivel de módulo/lección, sin arrastrar etapas enteras innecesarias.
- [ ] Cada paso obligatorio tiene una lección publicada de esquema 2 y referencias activas.
- [ ] Los objetivos y prerrequisitos están revisados y ordenados correctamente.
- [ ] Los ejercicios obligatorios cuentan con evaluación válida; los abiertos tienen revisión humana o rúbrica implementada.
- [ ] Los proyectos de hitos tienen criterios de aceptación reproducibles.
- [ ] HTML/CSS/JavaScript se enseñan antes de exigir React/Next.js.
- [ ] Accesibilidad se evalúa en código y producto, no solo mediante preguntas teóricas.
- [ ] Seguridad, rendimiento, testing y despliegue tienen prácticas verificables.
- [ ] Vídeos aprobados pedagógicamente son complementarios, nunca sustitutos de la lección.
- [ ] Una revisión humana independiente confirma exactitud, actualidad, nivel, idioma, atribución y licencias.
- [ ] Se ejecutan pruebas de publicación, progreso compartido, cambio de ruta y no duplicación de recompensas.

**Estado actual:** 0/686 lecciones publicadas en las etapas candidatas; 8 con authoring borrador en módulo 0.1; 0 rutas Frontend habilitables hoy. Esta cifra no significa que las 686 sean necesarias para la especialización: el mapa selectivo final reducirá y ordenará el alcance.

## 9. Referencias oficiales para orientar la producción

Estas referencias se usan como estándares y documentación técnica de consulta. No se copian sus textos ni se asume que una sola fuente cubra todo el temario.

- MDN, [Frontend Developer Curriculum](https://developer.mozilla.org/en-US/curriculum/): alcance de fundamentos, HTML semántico, CSS, JavaScript, accesibilidad, diseño, control de versiones y extensiones.
- MDN, [Core modules](https://developer.mozilla.org/en-US/curriculum/core/): secuencia base para HTML, CSS, JavaScript, accesibilidad, diseño y control de versiones.
- W3C, [WCAG 2.2](https://www.w3.org/TR/WCAG22/): referencia normativa de accesibilidad; se debe enseñar a interpretar y probar criterios aplicables.
- OWASP, [Cross Site Scripting Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html) y [DOM based XSS Prevention](https://cheatsheetseries.owasp.org/cheatsheets/DOM_based_XSS_Prevention_Cheat_Sheet.html): prevención de XSS y tratamiento seguro de datos no confiables.
- React, [Quick Start](https://react.dev/learn) y [Using TypeScript](https://react.dev/learn/typescript): conceptos de componentes y tipado con React.
- TypeScript, [React handbook](https://www.typescriptlang.org/docs/handbook/react.html): patrones y tipos en proyectos React.
- Playwright, [TypeScript](https://playwright.dev/docs/test-typescript): pruebas E2E con TypeScript y necesidad de ejecutar el chequeo de tipos por separado.
- MDN, [Resources for Educators](https://developer.mozilla.org/en-US/curriculum/resources-for-educators/): adaptar el alcance a objetivos del programa y revisar el currículo periódicamente.

## 10. Archivos inspeccionados

- `apps/roadmaps/data/ascenso_3_1.json`
- `apps/roadmaps/data/contenido_academico_0_1.json`
- `apps/roadmaps/knowledge.py`
- `apps/roadmaps/learning_paths.py`
- `apps/roadmaps/models.py`
- `apps/roadmaps/content_import.py`
- `docs/MATRIZ_MAPEO_ASCENSO_ESPECIALIZACIONES.md`
- `docs/CONTENIDO_ACADEMICO.md`
- `docs/AUDITORIA_EDITORIAL_MODULO_0_1_2026-12-20.md`
- `docs/PLANTILLA_EDITORIAL_LECCION.md`

**Límite de esta iteración:** auditoría documental del árbol Git y del authoring disponible. No se importó contenido, no se ejecutó una revisión humana de las ocho lecciones, no se aprobaron vídeos ni licencias, no se crearon matrículas y no se publicó ninguna ruta.

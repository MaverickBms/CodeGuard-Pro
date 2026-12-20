# Diseño funcional y técnico: rutas de aprendizaje y especializaciones

**Estado:** modelos, servicios, explorador y matrícula implementados en ramas de trabajo; el catálogo permanece vacío hasta que un editor publique rutas con contenido académico completo.  
**Ramas de trabajo:** diseño inicial en `feature/learning-paths-specializations`; primera implementación en `feature/learning-path-enrollments`.  
**Fecha:** 2026-12-20.  
**Alcance:** definir una capa de rutas flexibles sobre el currículo ASCENSO, sin reemplazarlo ni alterar su fuente oficial.

## Estado de implementación al 20-12-2026

La primera base de dominio está implementada en la rama `feature/learning-path-enrollments`:

- `RutaAprendizaje`: catálogo de especializaciones y cursos independientes, con estado editorial y versión activa.
- `VersionRuta`: versiones identificables de una ruta; una versión publicada no se puede reescribir desde el modelo.
- `PasoRuta`: referencia a exactamente una etapa, módulo o lección canónica, con orden, obligatoriedad y restricciones contra duplicados.
- `InscripcionRuta`: matrícula por usuario y versión, con estados activa/pausada/completada/abandonada y restricción de una sola ruta principal activa.
- `apps.roadmaps.learning_paths`: publicación transaccional, matrícula idempotente, cambio de ruta principal, pausa/reactivación y cálculo derivado del progreso.
- Administración Django con acción explícita de publicación validada y pruebas de dominio añadidas.
- El explorador muestra rutas publicadas desde la base de datos. Cada ruta publicada tiene página de detalle, matrícula, pausa/reactivación y selección de ruta principal; las matrículas existentes conservan su versión al publicarse una nueva.
- La publicación exige al menos un paso obligatorio, valida que cada lección incluida tenga contenido realmente disponible y aplica la puerta académica de esquema 2: objetivos, conocimientos previos, introducción, teoría técnica, explicación sencilla, conceptos, aplicaciones, evaluación, al menos un ejemplo guiado y un ejercicio evaluable. Los snapshots editoriales y offline deben ser esquema 2; el contenido legado se adapta a la misma validación. No se publican contenedores vacíos ni pasos solapados.

**Límites actuales:** no hay rutas cargadas/publicadas de forma predeterminada, importador de currículo ni diagnóstico. La interfaz de detalle e inscripción funciona cuando el catálogo editorial contiene una ruta publicada. Las pruebas de dominio y vista están añadidas; la ejecución completa de CI sigue en curso. El cálculo de ruta solo lee `Progreso`; no crea progreso ni concede recompensas. La política H-03 de reapertura no destructiva está implementada en PR #31. El cierre automático de matrículas sigue pendiente hasta definir qué ocurre si se reabre un recurso de una ruta ya completada. La puerta de publicación exige contenido académico de esquema 2, con estructura técnica completa, objetivos, conocimientos previos, ejemplo guiado, ejercicio evaluable y procedencia documentada. Los snapshots editoriales y paquetes offline deben haber superado sus controles de publicación; el contenido legado debe superar la misma validación. Esta puerta comprueba estructura y disponibilidad, pero no sustituye la revisión pedagógica humana de exactitud, accesibilidad, actualidad y adecuación de cada explicación.

## 1. Resumen ejecutivo

CodeGuard debe permitir que cada estudiante elija cómo organizar su formación:

1. **ASCENSO integral:** recorrido curricular amplio, secuencial y recomendado para construir fundamentos sólidos.
2. **Especialización:** ruta guiada hacia un perfil o ámbito profesional (por ejemplo, Frontend, Backend, Ciberseguridad o Ciencia de Datos).
3. **Cursos independientes:** aprendizaje puntual de una tecnología, herramienta o competencia sin inscribirse en una ruta profesional completa.

Las tres modalidades deben coexistir. El estudiante puede cambiar de enfoque, matricularse en más de una ruta, pausar una especialización y regresar a ASCENSO sin perder progreso.

La decisión arquitectónica esencial es que una ruta de aprendizaje no debe convertirse en una copia del roadmap ni duplicar lecciones, evaluaciones, intentos o recompensas. Debe ser una **capa de composición y orientación** que ordene recursos académicos existentes y futuros.

## 2. Referencia de producto: qué aprender de Coddy

Se revisaron las páginas públicas de Coddy en español y su documentación pública de recorridos y currículo:

- Página principal en español: https://coddy.tech/es
- Catálogo: https://coddy.tech/landing/es/courses
- Ayuda sobre recorridos, cursos y rutas: https://coddy.tech/help/es/choose-your-course
- Descripción del producto: https://coddy.tech/help/es/what-is-coddy
- Currículo público: https://github.com/coddytech/curriculum

Patrones relevantes observados:

- **Rutas orientadas a objetivos profesionales**, no únicamente a lenguajes.
- **Recorridos por tecnología o materia** que se pueden combinar dentro de una ruta profesional.
- **Catálogo independiente** para estudiar temas concretos.
- **Progreso conservado por recorrido** al cambiar de foco.
- **Evaluación diagnóstica** para reconocer conocimientos previos y permitir saltos controlados.
- **Aprendizaje práctico** mediante lecciones cortas, cuestionarios, retos, proyectos y feedback.
- **Progreso visible y hitos** para sostener la motivación.

Estos patrones se toman como referencia funcional, no como material para copiar. CodeGuard debe definir sus propios contenidos, taxonomía, diseño, identidad, textos, evaluaciones y experiencia.

## 3. Principios no negociables

1. ASCENSO sigue siendo el currículo maestro y conserva su estructura, fuente, edición, etapas y prerrequisitos oficiales.
2. Las especializaciones no alteran ni reescriben ASCENSO.
3. Una lección, ejercicio o evaluación tiene una identidad canónica; una ruta solo la referencia.
4. El progreso académico se registra una sola vez por usuario y recurso. El progreso de una ruta se deriva de esos registros.
5. Inscribirse, cambiar de ruta o saltar un contenido no concede XP, monedas, logros ni aprobación por sí mismo.
6. Los saltos diagnósticos requieren evidencia y deben dejar trazabilidad.
7. Ninguna ruta se anuncia como disponible si sus recursos no existen, no están revisados o no están publicados.
8. Las rutas deben indicar nivel, objetivos, requisitos, alcance, recursos disponibles, duración estimada y limitaciones.
9. La aplicación debe seguir funcionando offline-first. Las rutas y su progreso deben poder almacenarse localmente.
10. Los datos de rutas y currículo deben versionarse para que una actualización no invalide el progreso histórico.

## 4. Modelo de experiencia

### 4.1. Selector inicial

Al entrar por primera vez al espacio académico, presentar tres decisiones comprensibles:

- **Quiero una formación completa:** comenzar ASCENSO.
- **Tengo un objetivo profesional:** explorar especializaciones.
- **Quiero aprender algo concreto:** abrir el catálogo de cursos.

No forzar una elección definitiva. Debe existir una opción «Aún no lo sé» que recomiende ASCENSO o un diagnóstico breve sin bloquear el acceso.

### 4.2. Explorador de especializaciones

Cada tarjeta de ruta debe mostrar:

- Nombre y descripción breve.
- Perfil al que se dirige.
- Qué será capaz de construir o resolver el estudiante.
- Nivel de entrada y conocimientos previos.
- Tecnologías y competencias principales.
- Número de etapas/módulos disponibles y pendientes de desarrollo.
- Duración estimada, solo cuando exista una estimación defendible.
- Estado editorial: disponible, en desarrollo o planificada.
- Prerrequisitos y rutas relacionadas.
- Acción para ver el plan antes de inscribirse.

No mostrar porcentajes de cobertura engañosos ni presentar una ruta planificada como curso disponible.

### 4.3. Panel de ruta

Una vez inscrito, mostrar:

- Objetivo final y competencias.
- Mapa de pasos ordenados.
- Paso actual y siguiente paso recomendado.
- Prerrequisitos y razones de bloqueo.
- Progreso completado, en curso y pendiente.
- Proyectos y evaluaciones que constituyen hitos.
- Recursos alternativos y cursos complementarios.
- Acción para pausar, cambiar de ruta o volver a ASCENSO.

### 4.4. Cambio de enfoque

El cambio de ruta no reinicia el progreso. Si una misma lección forma parte de ASCENSO y de Backend, completarla una vez debe reflejarse en ambas rutas. No se debe repetir el curso solo para incrementar el porcentaje de otra ruta.

El usuario puede tener varias rutas inscritas, pero el producto puede destacar una como **ruta principal activa** para ordenar el dashboard. Cambiar la ruta principal es una preferencia de navegación, no una operación destructiva.

## 5. Catálogo inicial propuesto

Estas son familias de especialización candidatas, no una afirmación de que ya existan todos sus contenidos:

| Familia | Objetivo de aprendizaje | Componentes típicos |
|---|---|---|
| Ingeniería de software | Diseñar, construir, probar y mantener software | Programación, algoritmos, estructuras de datos, Git, pruebas, arquitectura |
| Frontend | Crear interfaces web accesibles y adaptables | HTML, CSS, JavaScript/TypeScript, UX, frameworks, pruebas |
| Backend | Construir servicios, APIs y persistencia | Lenguaje, HTTP, APIs, SQL, autenticación, seguridad, pruebas |
| Full Stack | Construir una aplicación web de extremo a extremo | Frontend, backend, bases de datos, integración y despliegue |
| Ciberseguridad | Comprender, proteger y evaluar sistemas de forma ética | Redes, Linux, fundamentos de seguridad, hardening, respuesta a incidentes |
| Datos y analítica | Transformar datos en información verificable | SQL, hojas de cálculo, Python, estadística, visualización |
| Ciencia de datos e IA | Preparar datos, entrenar y evaluar modelos | Python, estadística, álgebra, ML, evaluación y ética |
| Desarrollo móvil | Construir aplicaciones para dispositivos | Fundamentos, UI móvil, persistencia, APIs, pruebas |
| Desarrollo de videojuegos | Diseñar e implementar experiencias interactivas | Programación, matemáticas, motores, física, IA de juego, proyectos |
| DevOps y nube | Automatizar entrega y operación de software | Linux, redes, Git, CI/CD, contenedores, observabilidad, nube |
| QA y testing | Diseñar pruebas y asegurar calidad | Fundamentos, pruebas funcionales, automatización, API, rendimiento |
| Redes e infraestructura | Diseñar, diagnosticar y proteger redes | OSI/TCP-IP, direccionamiento, subnetting, servicios y laboratorios |

**Recomendación de lanzamiento:** no publicar las doce rutas de una vez. Empezar con un catálogo visible de rutas planificadas y activar solo aquellas que superen la puerta de calidad y tengan recursos suficientes. La primera selección debe depender de un mapeo real del contenido ASCENSO y de la capacidad de desarrollar material original.

## 6. Relación entre ASCENSO y las especializaciones

ASCENSO debe actuar como currículo de referencia. Cada especialización selecciona y ordena competencias y recursos de ASCENSO, y puede añadir cursos específicos cuando exista una necesidad formativa no cubierta.

Ejemplo conceptual de Backend:

1. Fundamentos de informática y programación.
2. Un lenguaje principal.
3. Estructuras de datos y algoritmos necesarios.
4. Linux y terminal.
5. Git y control de versiones.
6. HTTP y diseño de APIs.
7. Bases de datos y SQL.
8. Autenticación y seguridad.
9. Pruebas automatizadas.
10. Proyecto integrador y despliegue.

Este orden es ilustrativo y no debe importarse como currículo oficial sin contrastarlo con ASCENSO, sus prerrequisitos y fuentes. El valor de la ruta es ordenar recursos y mostrar la relación entre ellos, no crear un segundo currículo desconectado.

### 6.1. Núcleo común y ramas

Identificar competencias compartidas entre especializaciones. Por ejemplo, Git, terminal, fundamentos de programación, redes y bases de datos pueden alimentar varias rutas.

Cuando un recurso común se completa, debe contar para todas las rutas que lo incluyan. La ruta puede ofrecer profundidad adicional o proyectos distintos sin duplicar el registro de finalización de la misma lección.

### 6.2. Cursos independientes

Un curso independiente debe poder existir sin pertenecer a una especialización. Posteriormente puede incorporarse a varias rutas mediante referencias. La matrícula en un curso no debe implicar matrícula automática en todas las rutas que lo contengan.

## 7. Modelo de dominio propuesto

La arquitectura actual de `apps.roadmaps` ya contiene `Roadmap`, `Etapa`, `Modulo`, `Leccion`, `Prerrequisito` y `Progreso`. Se debe reutilizar esa estructura.

Entidades nuevas propuestas para una fase posterior:

- **LearningPath / RutaAprendizaje:** identidad, slug, título, descripción, objetivo profesional, nivel, estado editorial, versión, duración estimada y ruta destacada.
- **LearningPathVersion:** versión inmutable de la composición publicada. Permite actualizar una ruta sin cambiar retrospectivamente el itinerario histórico de una matrícula.
- **LearningPathStep / PasoRuta:** orden, título contextual, objetivo, obligatoriedad, tipo de hito y referencia a un recurso existente.
- **PathEnrollment / InscripcionRuta:** usuario, versión de ruta, estado (activa, pausada, completada, abandonada), fecha de inicio y ruta principal.
- **PathPrerequisite / PrerrequisitoRuta:** dependencias entre pasos/rutas, con justificación y validación de ciclos.
- **DiagnosticAttempt / IntentoDiagnostico:** respuestas, versión de prueba, puntuación, criterios demostrados, decisión y auditoría del salto.
- **PathRecommendation / RecomendacionRuta:** recomendación explicable derivada de objetivos y nivel; no sustituye la decisión del usuario.

### Decisión de integridad

Evitar inicialmente una relación polimórfica libre basada solo en `content_type + object_id` si no puede garantizar integridad referencial. Preferir una referencia explícita y validada a los tipos académicos que realmente soporta el MVP (por ejemplo, etapa, módulo o lección), con una restricción que garantice exactamente un destino. Si luego aparece una entidad formal de curso, ampliar el modelo mediante una migración deliberada.

No crear tablas de progreso duplicadas para cada paso. El estado de un paso se calcula a partir del progreso canónico del recurso y de los criterios de la ruta. Si se necesita guardar una excepción o equivalencia diagnóstica, debe registrarse como evidencia auditable, no como una finalización ficticia.

## 8. Reglas de progreso, desbloqueo y recompensas

- Completar un recurso canónico actualiza el avance de todas las rutas inscritas que lo referencien.
- Una ruta no puede marcar un recurso como aprobado si el recurso no está aprobado por el mecanismo académico correspondiente.
- Una coincidencia estática de palabras, un intento pendiente o una revisión no resuelta no equivale a aprobación.
- XP y monedas se conceden por eventos académicos elegibles, no por cada ruta que reutiliza el mismo recurso.
- Los hitos de ruta pueden otorgar una recompensa propia, pero deben tener identificador de evento único e idempotencia.
- La finalización de ruta exige todos los pasos obligatorios y criterios de cierre definidos en su versión.
- Un cambio de versión de ruta no debe borrar matrículas ni progresos previos.
- Los desbloqueos deben comprobar prerrequisitos del recurso y de la ruta; la interfaz no es una barrera de seguridad suficiente.

## 9. Diagnóstico y reconocimiento de conocimientos previos

El diagnóstico debe servir para ubicar al estudiante, no para regalar progreso.

Flujo propuesto:

1. El usuario declara su objetivo y experiencia.
2. Se le ofrece una evaluación corta alineada a competencias concretas.
3. Cada pregunta o reto tiene una relación explícita con una competencia y una versión de contenido.
4. El sistema calcula qué objetivos están demostrados, cuáles necesitan práctica y cuáles no se evaluaron.
5. El estudiante puede aceptar la recomendación o comenzar desde el principio.
6. Un salto solo se concede cuando los criterios y el umbral están definidos y revisados.
7. Se conserva el resultado, la versión de la prueba y la justificación de la decisión.

En la primera versión, limitar el diagnóstico a cuestionarios objetivos y ejercicios que tengan evaluadores fiables. No usar IA generativa como único juez de competencias ni permitir que una prueba de opción múltiple certifique habilidades prácticas complejas.

## 10. Requisitos de calidad, accesibilidad y privacidad

- Navegación por teclado y etiquetas accesibles.
- Diseño responsive y estados vacíos claros.
- Descripciones comprensibles para principiantes.
- No usar exclusivamente color para diferenciar estados.
- No inferir capacidades o empleabilidad a partir de un cuestionario breve.
- Explicar por qué se recomienda una ruta y permitir descartarla.
- Evitar perfiles profesionales rígidos: las rutas son orientativas y combinables.
- Registrar solo los datos necesarios para personalizar el aprendizaje.
- Mantener modo offline y sincronización futura sin pérdida de progreso.
- Medir rendimiento de consultas; evitar N+1 al calcular progreso de muchas rutas.

## 11. Plan de implementación por entregas

### Fase A — Auditoría y mapeo (primera entrega técnica)

1. Inventariar las 33 etapas, módulos, prerrequisitos y objetivos de ASCENSO.
2. Identificar qué competencias y recursos están desarrollados, revisados y publicados.
3. Construir una matriz de cobertura por especialización candidata.
4. Detectar contenidos compartidos y vacíos curriculares.
5. Proponer 2–3 rutas piloto con evidencia de cobertura real.
6. No modificar progreso, modelos ni recompensas todavía.

**Salida:** catálogo priorizado y matriz de mapeo aprobable.

### Fase B — Modelo y administración

1. **Implementado en PR #30:** entidades de ruta, versión, paso y matrícula; PR #32 añade protecciones frente a operaciones ORM masivas.
2. **Implementado parcialmente:** restricciones de unicidad, exactamente un recurso por paso, una ruta principal activa y validación de pertenencia al roadmap. Los ciclos y prerrequisitos entre pasos aún no están modelados.
3. **Implementado parcialmente:** administración básica y estados borrador/planificada/publicada/archivada. Falta flujo editorial formal de revisión/aprobación y permisos específicos.
4. Pendiente: importador declarativo e idempotente de rutas.
5. **Pruebas añadidas:** integridad, versionado, matrículas, progreso canónico, puerta editorial y protecciones ORM. La suite completa debe terminar en CI; faltan pruebas de concurrencia real.

### Fase C — Experiencia de usuario

1. **Implementado en PR #28:** selector de modalidad y entrada al catálogo.
2. **Implementado parcialmente en PR #30:** el explorador muestra rutas publicadas y existe detalle de ruta.
3. **Implementado en PR #30:** matrícula, pausa/reactivación y cambio de ruta principal, con control de propietario.
4. **Implementado parcialmente en PR #30:** detalle con pasos y porcentaje derivado; falta una vista de progreso más rica y navegación contextual.
5. **Base implementada:** el modelo distingue especializaciones y cursos independientes; faltan datos editoriales y relaciones de rutas.
6. **Parcial:** estilos responsive y formularios con CSRF; falta auditoría completa de accesibilidad y pruebas de funcionamiento offline.

### Fase D — Diagnóstico y progreso

1. Diagnósticos versionados.
2. Reconocimiento de competencias.
3. Saltos controlados y auditables.
4. Cálculo de avance derivado.
5. Idempotencia de hitos y recompensas.
6. Pruebas de concurrencia y regresión.

### Fase E — Piloto y expansión

1. Publicar 2–3 rutas con contenido suficiente.
2. Evaluar finalización, puntos de abandono y errores de recomendación.
3. Corregir vacíos pedagógicos.
4. Ampliar catálogo solo después de revisión editorial.

## 12. Criterios de aceptación del MVP

- Un estudiante puede elegir ASCENSO, una especialización o un curso independiente.
- Puede inscribirse y cambiar de ruta sin perder progreso.
- Una lección compartida se completa una sola vez y se refleja en todas las rutas relevantes.
- Las rutas publicadas solo contienen recursos aprobados y accesibles.
- Los prerrequisitos se respetan en navegación y backend.
- Una ruta pausada puede reanudarse.
- La versión de ruta queda asociada a la matrícula.
- El cálculo de progreso no genera XP ni modifica estados académicos.
- Las recompensas no se duplican al completar un recurso compartido.
- Los diagnósticos guardan evidencia y no alteran el progreso sin reglas explícitas.
- Existen pruebas automatizadas de casos positivos, negativos, aislamiento y concurrencia.
- La experiencia funciona en el modo local/offline-first.
- Se puede exportar o auditar el progreso del usuario sin depender de un servicio externo.

## 13. Riesgos y decisiones pendientes

| Riesgo | Mitigación |
|---|---|
| Crear demasiadas rutas sin contenido | Publicar pocas rutas piloto y mostrar estados honestos de disponibilidad. |
| Duplicar currículo y progreso | Componer rutas con referencias a recursos canónicos. |
| Recompensar dos veces un recurso compartido | Eventos idempotentes y recompensas desacopladas del porcentaje de ruta. |
| Saltos diagnósticos incorrectos | Pruebas versionadas, criterios explícitos y auditoría. |
| Cambios de ASCENSO que rompan rutas | Versionado de rutas y validación de referencias al actualizar currículo. |
| Rutas demasiado rígidas | Permitir cursos optativos, rutas paralelas y cambio de enfoque. |
| Confundir ruta con certificación profesional | Explicar alcance y límites; no prometer empleabilidad ni acreditación externa. |
| Contenido insuficiente en áreas avanzadas | No activar una ruta hasta superar la puerta editorial y práctica. |

Decisiones que deben tomarse con evidencia durante la auditoría: rutas piloto, pasos exactos de cada una, competencias compartidas, reglas de diagnóstico y criterios de finalización. No deben inventarse basándose solo en los nombres de las etapas.

## 14. Siguiente trabajo recomendado

La siguiente entrega debe ser la **matriz de mapeo curricular ASCENSO → especializaciones**, no una migración de base de datos inmediata. Primero se debe demostrar qué partes del currículo existente sustentan cada ruta y qué contenidos faltan. Después se implementará el modelo de rutas sobre recursos reales, manteniendo intactos el roadmap oficial y el progreso actual.

---

**Nota de estado:** existen modelos, servicios e interfaz de matrícula para rutas publicadas. No se han cargado rutas curriculares reales por defecto; diagnósticos, recomendaciones y finalización automática siguen pendientes.

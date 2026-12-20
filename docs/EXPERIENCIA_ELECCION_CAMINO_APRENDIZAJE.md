# Experiencia de entrada y elección del aprendizaje

**Estado:** selector de entrada y búsqueda puntual implementados en PR #28; catálogo de rutas, detalle, matrículas, pausa/reactivación, ruta principal y progreso derivado implementados en PR #30. La publicación exige calidad académica de esquema 2 en PR #33. No hay especializaciones publicadas por defecto; las preferencias de modalidad inicial y los diagnósticos siguen pendientes.
**Rama:** `feature/learning-paths-specializations`.
**Fecha:** 2026-12-20.
**Relacionado:** `DISENO_RUTAS_APRENDIZAJE_ESPECIALIZACIONES.md` y `MATRIZ_MAPEO_ASCENSO_ESPECIALIZACIONES.md`.

## 1. Objetivo

Al entrar al espacio de aprendizaje, la persona decide qué quiere conseguir. CodeGuard no debe asumir que todos desean completar ASCENSO ni que todo estudiante necesita una especialización profesional.

La elección inicial es una preferencia de navegación y planificación, no una matrícula irreversible, una evaluación de capacidad ni una condición de acceso.

## 2. Las tres entradas

### A. Seguir ASCENSO

**Texto de interfaz:** «Quiero una formación completa».

- Explicar que ASCENSO es el recorrido integral y progresivo de CodeGuard.
- Mostrar su nivel de avance, etapas y prerrequisitos.
- Permitir comenzar desde el inicio o continuar donde quedó.
- Conservar la secuencia y las reglas oficiales de ASCENSO.
- No exigir que el usuario complete ASCENSO para explorar otras opciones.

### B. Elegir una especialización

**Texto de interfaz:** «Tengo un objetivo profesional».

- Mostrar perfiles como Frontend, Backend, Full Stack, Ciberseguridad, DevOps, QA y Datos.
- Permitir comparar objetivo, competencias, conocimientos previos y contenido realmente disponible.
- Mostrar explícitamente si una ruta está disponible, en desarrollo o planificada.
- Permitir consultar el plan antes de inscribirse.
- No convertir una lista de tecnologías en una promesa de formación completa: cada ruta publicada debe superar la puerta editorial y de evaluación.

### C. Aprender algo específico

**Texto de interfaz:** «Quiero aprender algo concreto».

- Ofrecer búsqueda por tema, tecnología, lenguaje, herramienta o competencia.
- Permitir navegar por categorías y niveles.
- Mostrar resultados de recursos académicos existentes y publicados, no solo títulos del roadmap.
- Si el tema solicitado no tiene material disponible, informar con claridad y ofrecer temas relacionados que sí estén publicados. No crear una matrícula vacía ni mostrar un curso ficticio.
- Permitir que un curso independiente se estudie sin matricularse en una ruta profesional.

La búsqueda específica debe poder iniciarse sin completar un test vocacional ni seleccionar una especialización.

## 3. Pantalla inicial y microcopy

Título: **¿Qué te gustaría aprender hoy?**

Subtítulo: «Elige un recorrido completo, una meta profesional o un tema puntual. Puedes cambiar de camino cuando quieras y conservarás tu progreso».

Tres opciones principales:

1. **Formación completa — ASCENSO**
   «Avanza desde los fundamentos hasta proyectos profesionales con una ruta estructurada».
   Acción: «Explorar ASCENSO» / «Continuar ASCENSO».

2. **Especialización profesional**
   «Enfócate en un perfil y desarrolla las competencias que necesitas para construir proyectos en ese campo».
   Acción: «Explorar especializaciones».

3. **Tema o tecnología específica**
   «Aprende algo puntual sin tener que inscribirte en una ruta completa».
   Acción: «Buscar qué aprender».

Enlace secundario: «Todavía no lo sé». Abre una orientación breve y opcional; nunca bloquea el catálogo ni inscribe automáticamente al usuario.

## 4. Flujos funcionales

### 4.1. Primera visita

1. Resolver identidad y estado de sesión mediante el mecanismo existente.
2. Consultar progreso canónico existente.
3. Presentar las tres entradas sin marcar ninguna como obligatoria.
4. Si el usuario elige ASCENSO, llevarlo al roadmap y ofrecer continuar o comenzar.
5. Si elige especialización, abrir el explorador y permitir ver detalles antes de matricularse.
6. Si elige tema específico, abrir el catálogo con búsqueda enfocada.
7. Guardar la preferencia de ruta principal solo después de una acción explícita del usuario.

### 4.2. Usuario que ya tiene progreso

- No mostrar el selector como si fuera una persona nueva.
- En el dashboard, conservar la ruta principal y ofrecer «Explorar otras formas de aprender».
- Si no tiene ruta principal, sugerir retomar su último contexto académico sin impedir que elija otra cosa.
- Nunca reiniciar, duplicar ni migrar destructivamente el progreso por cambiar la preferencia.

### 4.3. Cambiar de camino

- Permitir pausar una ruta, activar otra y volver después.
- La ruta principal controla la organización del dashboard, no el acceso a recursos ya disponibles.
- Varias matrículas pueden coexistir; cada una tiene estado y versión.
- La finalización de una lección canónica se refleja en todos los itinerarios que la referencien.
- No volver a premiar el mismo evento académico por aparecer en otra ruta.

### 4.4. Combinar especializaciones

Ejemplo: Frontend + Backend.

- Mostrar un núcleo común compartido.
- Permitir agregar una segunda especialización.
- Identificar recursos ya completados y no pedir repetirlos.
- Mostrar las competencias exclusivas de cada rama y el proyecto integrador que las conecta.
- No declarar que el usuario domina una especialización solo por haber completado los contenidos compartidos.

## 5. Búsqueda específica: comportamiento y estados

La búsqueda debe admitir coincidencias en título, descripción, etiquetas, tecnología y competencia. Debe ordenar resultados por relevancia y nivel, sin confundir popularidad con calidad académica.

Cada resultado muestra:
- Título y tipo de recurso.
- Nivel y objetivo de aprendizaje.
- Estado editorial/publicación.
- Requisitos conocidos.
- Qué incluye: lecciones, ejercicios, laboratorios, evaluación o proyecto, solo cuando existan.
- Progreso del usuario si ya comenzó o completó el recurso.
- Acción contextual: «Comenzar», «Continuar», «Repasar» o «Ver detalles».

Estados necesarios:
- Consulta vacía: categorías y temas sugeridos.
- Resultados encontrados: lista filtrable.
- Sin coincidencias: sugerencias y opción de limpiar filtros.
- Tema reconocido pero sin contenido publicado: mensaje transparente y recursos relacionados disponibles.
- Recurso no publicado o en revisión: no permitir iniciar ni presentarlo como disponible.

No usar la existencia de un registro de Leccion o Modulo como prueba suficiente de que el contenido está listo. La disponibilidad debe respetar los estados editoriales y de publicación ya existentes.

## 6. Reglas de progreso y evaluación

1. El progreso pertenece al usuario y al recurso académico canónico, no a la ruta que lo presenta.
2. La ruta calcula su avance a partir de los recursos y criterios que contiene.
3. Un paso opcional no bloquea el objetivo final salvo que la definición versionada de la ruta lo indique.
4. Los prerrequisitos académicos existentes siguen vigentes; una ruta no los omite por conveniencia de interfaz.
5. Un diagnóstico puede recomendar repaso o registrar equivalencias demostradas, pero no debe fabricar aprobaciones.
6. Las evaluaciones mantienen sus reglas de intentos, aprobación y revisión humana.
7. La inscripción, el cambio de ruta y el diagnóstico no conceden por sí mismos XP, monedas ni logros.
8. Un recurso compartido no genera recompensas duplicadas al reflejarse en más de una ruta.

## 7. Estados de publicación

Separar el estado editorial del estado de matrícula.

Estados editoriales sugeridos:
- `borrador`: contenido en edición; invisible para iniciar.
- `revision`: en revisión técnica o académica; no disponible.
- `publicado`: cumple la puerta de calidad y puede iniciarse.
- `retirado`: no admite nuevas matrículas; el historial permanece consultable.

Estados de ruta:
- `planificada`: existe el diseño, pero no se ofrece como ruta cursable.
- `en_desarrollo`: se muestra como próxima o en construcción, claramente etiquetada.
- `disponible`: sus pasos obligatorios están publicados y verificados.
- `archivada`: no admite nuevas matrículas.

Una ruta no debe estar `disponible` si contiene pasos obligatorios sin recurso publicado, si sus dependencias son inválidas o si carece de criterios de salida verificables.

## 8. Criterios de aceptación

- [ ] Un usuario nuevo puede elegir ASCENSO, especialización o tema específico.
- [ ] Ninguna elección se impone ni bloquea las otras dos.
- [ ] El usuario puede explorar detalles antes de inscribirse.
- [ ] La búsqueda específica no exige elegir una ruta profesional.
- [ ] Los resultados distinguen recursos publicados de contenido en borrador.
- [ ] Un tema sin contenido disponible no produce una matrícula vacía.
- [ ] El usuario puede cambiar de ruta sin perder progreso.
- [ ] Un recurso compartido se completa una sola vez y cuenta en todas las rutas pertinentes.
- [ ] Las recompensas no se duplican por reutilizar el recurso.
- [ ] Las especializaciones combinadas mantienen separados sus objetivos y requisitos exclusivos.
- [ ] La interfaz explica por qué un paso está bloqueado.
- [ ] La experiencia funciona con la arquitectura offline-first y no depende de servicios remotos para consultar el progreso local.
- [ ] Existen pruebas de permisos, estados editoriales, progreso compartido, cambios de ruta, concurrencia y recompensas idempotentes.
- [ ] Las pruebas y verificaciones se registran con resultados reales; escribir una prueba no equivale a haberla ejecutado.

## 9. Orden recomendado de implementación

1. **Descubrimiento:** selector de entrada, catálogo de rutas y página de detalle; contenido solo de lectura.
2. **Búsqueda puntual:** búsqueda de recursos publicados y estados vacíos/no disponibles.
3. **Matrícula:** activar, pausar y cambiar ruta principal con persistencia local.
4. **Progreso derivado:** enlazar pasos de ruta con recursos canónicos sin duplicar progreso.
5. **Rutas combinadas:** núcleo compartido, varias matrículas y proyectos integradores.
6. **Diagnóstico:** únicamente después de definir evidencias, política de equivalencias y auditoría.
7. **Publicación gradual:** activar rutas solo al superar revisión editorial, técnica y pedagógica.

## 10. Fuera de alcance del primer MVP

- Recomendaciones automáticas que infieran una carrera o perfil a partir de datos personales.
- Certificaciones profesionales no respaldadas por evaluaciones y proyectos verificables.
- Saltos automáticos de etapas por porcentaje o por auto declaración.
- Contenido generado sin revisión presentado como material oficial.
- Gamificación o recompensas nuevas sin una política de economía y eventos definida.

## 11. Decisión de producto

La experiencia debe ser **elección libre con orientación, no un embudo obligatorio**. ASCENSO es la opción integral; las especializaciones son opciones por objetivo; el aprendizaje puntual es acceso directo a una necesidad concreta. Las tres modalidades deben compartir una base académica coherente, el progreso canónico y controles editoriales estrictos.

# Matriz de mapeo curricular ASCENSO 3.1 → especializaciones

**Estado:** análisis preliminar de cobertura curricular; no constituye publicación de rutas.  
**Fecha:** 2026-12-20.  
**Fuente maestra:** `apps/roadmaps/data/ascenso_3_1.json`, ASCENSO 3.1 (consolidación 2026-10-29).  
**Rama:** `feature/learning-paths-specializations`.

## 1. Propósito y método

Esta matriz identifica cómo podrían componerse rutas profesionales reutilizando las 33 etapas de ASCENSO 3.1. Se revisaron los títulos, objetivos y módulos del JSON maestro. La correspondencia es temática y curricular; **no certifica que las lecciones estén desarrolladas, publicadas o evaluadas**.

Estados usados:

- **Base:** conocimiento transversal que conviene conservar.
- **Núcleo:** etapa central para el perfil.
- **Complemento:** etapa o contenido que amplía el perfil según el objetivo.
- **Brecha:** contenido que el roadmap actual no cubre con suficiente especificidad o profundidad.
- **No habilitada:** no se debe publicar una ruta hasta contar con contenido y evaluación revisados.

La fuente oficial ASCENSO no se modifica con esta matriz.

## 2. Diagnóstico del currículo existente

El mapa maestro ya contiene una base relevante para múltiples perfiles:

- Fundamentos: etapas 0–6.
- Infraestructura y datos: etapas 7–10.
- Desarrollo web y backend: etapas 11–16.
- Calidad y diseño de software: etapas 17–18.
- Operación y entrega: etapa 19.
- Seguridad de software y ciberseguridad: etapas 20–31.
- Proyecto profesional: etapa 32.

La estructura permite construir rutas diferenciadas sin duplicar todo el currículo. Sin embargo, la cobertura temática del roadmap no equivale a contenido académico listo: la auditoría editorial previa encontró ocho lecciones desarrolladas en el módulo 0.1, y ese contenido permanece en borrador. La mayor parte de los 1.946 títulos sigue pendiente de desarrollo editorial.

## 3. Núcleo compartido recomendado

| Competencia transversal | Etapas | Uso en las rutas |
|---|---:|---|
| Método de aprendizaje, investigación, herramientas y depuración | 0 | Base común |
| Arquitectura y representación de información | 1 | Base para software, sistemas y seguridad |
| Pensamiento computacional, lógica y matemáticas | 2 | Base común |
| Fundamentos de programación (Java en ASCENSO) | 3 | Base de programación; no sustituye lenguajes específicos de cada perfil |
| POO, paradigmas y diseño | 4 | Base de ingeniería |
| Git, GitHub, terminal y modularidad | 5 | Base de trabajo profesional |
| Estructuras de datos y algoritmos | 6 | Base de resolución de problemas |
| Sistemas operativos y administración | 7 | Base de infraestructura, backend y seguridad |
| Redes y protocolos | 8 | Base de backend, DevOps y ciberseguridad |
| Bases de datos relacionales y SQL | 9 | Base de backend, full stack y datos |
| NoSQL y almacenamiento moderno | 10 | Complemento para backend y datos |
| HTTP, APIs y comunicación entre sistemas | 13 | Base de desarrollo web y servicios |
| Testing y aseguramiento de calidad | 17 | Base de calidad profesional |
| Arquitectura, diseño y planeación | 18 | Base de ingeniería avanzada |
| DevOps, contenedores, CI/CD y servidores | 19 | Base de entrega y operación |
| Desarrollo seguro de software | 20 | Base de seguridad aplicada |
| Proyecto profesional y portafolio | 32 | Hito de salida |

No todas las rutas deben incluir cada etapa. El mapa de dependencias y el objetivo profesional determinan el orden y el nivel requerido.

## 4. Rutas candidatas y mapeo inicial

### 4.1. Ingeniería de software

**Objetivo:** construir, probar, mantener y evolucionar software con fundamentos sólidos.

| Orden propuesto | Etapa | Función |
|---:|---:|---|
| 1 | 0 | Método e investigación |
| 2 | 1 | Fundamentos de computación |
| 3 | 2 | Lógica y pensamiento computacional |
| 4 | 3 | Programación con Java |
| 5 | 4 | POO y diseño |
| 6 | 5 | Git, terminal y modularidad |
| 7 | 6 | Estructuras y algoritmos |
| 8 | 7 | Sistemas operativos |
| 9 | 9 | SQL y modelado de datos |
| 10 | 13 | HTTP y APIs |
| 11 | 17 | Testing |
| 12 | 18 | Arquitectura y diseño |
| 13 | 32 | Proyecto y portafolio |

**Brechas:** prácticas amplias de ingeniería en equipo, revisión de código, mantenimiento de sistemas existentes, observabilidad y proyectos con requisitos cambiantes. Parte aparece en el currículo, pero necesita material y proyectos verificables.

### 4.2. Frontend Developer

**Objetivo:** construir interfaces web interactivas, accesibles, adaptables y mantenibles.

| Orden propuesto | Etapa | Función |
|---:|---:|---|
| 1 | 0 | Método y herramientas de aprendizaje |
| 2 | 2 | Lógica y algoritmos iniciales |
| 3 | 3–4 | Fundamentos de programación y diseño |
| 4 | 5 | Git, GitHub y terminal |
| 5 | 11 | HTML, accesibilidad, CSS y diseño de interfaces |
| 6 | 12 | JavaScript, TypeScript, React y Next.js |
| 7 | 13 | HTTP, APIs y consumo de servicios |
| 8 | 17 | Testing y calidad |
| 9 | 18 | Diseño y arquitectura |
| 10 | 19 | Despliegue y CI/CD |
| 11 | 32 | Proyecto profesional |

**Brechas:** proyectos frontend publicados y revisados, pruebas reales de accesibilidad, compatibilidad entre navegadores, rendimiento web, seguridad del cliente y prácticas de diseño de componentes a escala. El contenido de la etapa 12 debe verificarse por versión de herramientas para evitar material obsoleto.

### 4.3. Backend Developer

**Objetivo:** construir APIs y servicios robustos, seguros, observables y conectados a sistemas de datos.

| Orden propuesto | Etapa | Función |
|---:|---:|---|
| 1 | 0–6 | Base de aprendizaje, programación, diseño y algoritmos |
| 2 | 7–8 | Sistemas operativos y redes |
| 3 | 9–10 | SQL y almacenamiento NoSQL |
| 4 | 13 | HTTP y diseño de APIs |
| 5 | 14 | Backend con Java y Spring Boot |
| 6 | 15 | Backend con Node.js y NestJS |
| 7 | 16 | Alternativas PHP/Laravel y .NET |
| 8 | 17–18 | Testing y arquitectura |
| 9 | 19–20 | Despliegue y seguridad |
| 10 | 32 | Proyecto integrador |

**Decisión de diseño:** no convertir Java/Spring, Node/Nest y PHP/.NET en una sola secuencia obligatoria. Deben ser variantes o subrutas a partir de un núcleo backend común. El estudiante puede elegir una tecnología principal y consultar las demás como especializaciones alternativas.

**Brechas:** proyectos de API con autenticación, autorización, validación, paginación, límites de uso, observabilidad, migraciones, pruebas de integración y despliegue reproducible. Se debe evitar que una lista de frameworks se confunda con dominio profesional.

### 4.4. Full Stack Developer

**Objetivo:** construir una aplicación completa desde la interfaz hasta la persistencia y su despliegue.

**Secuencia candidata:** 0–6 como fundamentos; 9–10 para datos; 11–12 para frontend; 13 para comunicación; una rama backend de 14, 15 o 16; 17–20 para calidad, arquitectura, operación y seguridad; 32 para proyecto integrador.

**Brechas:** proyecto extremo a extremo mantenido a lo largo de toda la ruta, integración frontend/backend, gestión de secretos, observabilidad, despliegue, seguridad y pruebas de aceptación. La ruta debe seleccionar una sola pila tecnológica para el proyecto principal, evitando sobrecargar al principiante con tres backends.

### 4.5. Ciberseguridad

**Objetivo:** comprender, evaluar y proteger sistemas dentro de límites legales y éticos, con fundamentos de infraestructura y seguridad.

| Orden propuesto | Etapa | Función |
|---:|---:|---|
| 1 | 0–2 | Método, investigación y razonamiento |
| 2 | 3–6 | Programación, diseño y algoritmos |
| 3 | 7–8 | Sistemas operativos y redes |
| 4 | 9–10 | Fundamentos de datos |
| 5 | 20–21 | AppSec, fundamentos, riesgos y ética |
| 6 | 22 | Laboratorios y hardening |
| 7 | 23–26 | Reconocimiento, vulnerabilidades, pentesting autorizado, web/API y Active Directory |
| 8 | 27–28 | Blue Team, SOC, respuesta a incidentes y forense |
| 9 | 29–31 | Cloud/DevSecOps, IA de seguridad, bajo nivel y análisis de malware |
| 10 | 32 | Proyecto y portafolio |

**Riesgo pedagógico:** esta ruta es demasiado amplia para un único recorrido lineal de nivel inicial a avanzado. Debe dividirse en ramas claramente identificadas: fundamentos defensivos, AppSec, operaciones defensivas (Blue Team/SOC), evaluación ofensiva autorizada y seguridad cloud. Cada laboratorio debe ser seguro, aislado y explícitamente autorizado.

**Brechas:** laboratorios reproducibles con objetivos, alcance permitido, snapshots, datos sintéticos, criterios de evaluación y limpieza del entorno. No habilitar prácticas de explotación real contra terceros.

### 4.6. DevOps / Platform Engineering

**Secuencia candidata:** 0–6, 7–8, 9 (fundamentos de datos), 13, 17–20, 19 como núcleo y 29 como extensión de DevSecOps/Cloud Security; cerrar con 32.

**Brechas:** laboratorios de CI/CD reales, infraestructura como código, observabilidad, gestión de secretos, rollback, despliegue seguro y costes. La etapa 19 incluye Docker, servidores, Nginx, CI/CD, cloud, Kubernetes y Terraform, pero cada tema requiere práctica guiada y proyecto.

### 4.7. Analista de datos

**Secuencia candidata:** 0–2, 5, 9–10 y partes de 30, complementadas por una formación específica de herramientas y estadística.

**Brechas críticas:** Excel/hojas de cálculo, Python para análisis, NumPy, pandas, limpieza de datos, estadística aplicada, visualización, comunicación de hallazgos y proyectos con datasets. ASCENSO incluye bases de datos y matemáticas, pero no presenta todavía un itinerario completo de analítica.

**Estado:** no habilitar hasta crear el contenido faltante.

### 4.8. Ciencia de datos e IA

**Secuencia candidata:** 0–2, 3–6, 9–10, y etapa 30 como punto de entrada a IA/automatización, acompañada de formación adicional.

**Brechas críticas:** estadística inferencial, álgebra lineal, cálculo aplicado, Python científico, preparación de datos, aprendizaje supervisado/no supervisado, validación, métricas, sesgo, reproducibilidad, despliegue y MLOps. El título de la etapa 30 no cubre por sí solo un programa de ciencia de datos.

**Estado:** no habilitar como ruta profesional completa hasta ampliar y revisar esos contenidos.

### 4.9. Desarrollo móvil

**Secuencia candidata:** 0–6, 9, 13, 17–20 y 32 como base, pero requiere una rama tecnológica propia.

**Brechas críticas:** Android/Kotlin, iOS/Swift o Flutter/Dart; diseño móvil, ciclo de vida, navegación, persistencia local, consumo de APIs, permisos, accesibilidad móvil, pruebas en dispositivos y publicación. No hay una etapa móvil dedicada en ASCENSO 3.1.

**Estado:** no habilitar hasta diseñar contenido específico.

### 4.10. Desarrollo de videojuegos

**Secuencia candidata:** 0–6, 7 (herramientas/sistemas según el proyecto), 8 (multijugador y redes cuando aplique), 17–18 y 32.

**Brechas críticas:** motores y pipelines de juego, matemáticas 2D/3D, física, renderizado, animación, diseño de gameplay, IA de NPC, audio, optimización, publicación y proyectos completos en un motor. No existe una etapa dedicada a desarrollo de videojuegos en ASCENSO 3.1.

**Estado:** no habilitar hasta desarrollar una rama específica. El proyecto THE LOST KINGDOM puede servir como caso práctico interno, pero no sustituye un currículo general de videojuegos.

### 4.11. QA / Software Testing

**Secuencia candidata:** 0–6, 13, 17 como núcleo, 18, 20 y 32.

**Brechas:** automatización moderna por stack, pruebas de contrato, pruebas de API, integración en CI, pruebas de accesibilidad, datos de prueba, gestión de defectos y estrategia basada en riesgo. Debe distinguir QA, testing y aseguramiento de procesos.

### 4.12. Redes e infraestructura

**Secuencia candidata:** 0–2, 1, 5, 7–8 como núcleo, 21–22 para seguridad, y 19/29 como ampliación de operación/cloud.

**Brechas:** diseño de redes empresariales, troubleshooting sistemático, servicios de infraestructura, automatización de redes, laboratorios con topologías y documentación de cambios. La ruta debe incorporar prácticas seguras y entornos simulados.

## 5. Matriz resumida de cobertura

| Ruta | Etapas ASCENSO más relevantes | Ajuste curricular | Estado recomendado |
|---|---|---|---|
| Ingeniería de software | 0–7, 9, 13, 17–18, 32 | Alto | Candidata a piloto |
| Frontend | 0, 2–5, 11–13, 17–19, 32 | Alto | Candidata a piloto |
| Backend | 0–10, 13–20, 32 | Alto | Candidata a piloto |
| Full Stack | 0–6, 9–20, 32 | Alto | Candidata a piloto, tras elegir una pila |
| Ciberseguridad | 0–10, 13, 20–32 | Muy alto, pero extensa | Piloto por ramas |
| DevOps | 0–8, 13, 17–20, 29, 32 | Medio-alto | Segunda oleada |
| QA | 0–6, 13, 17–18, 20, 32 | Medio-alto | Segunda oleada |
| Redes | 0–2, 5, 7–8, 19, 21–22, 29 | Alto | Segunda oleada |
| Analista de datos | 0–2, 5, 9–10, 30 | Parcial | Bloqueada por brechas |
| Ciencia de datos / IA | 0–6, 9–10, 30 | Parcial | Bloqueada por brechas |
| Desarrollo móvil | Fundamentos y backend compartidos | Bajo | Bloqueada por brechas |
| Videojuegos | Fundamentos de programación y algoritmos | Bajo | Bloqueada por brechas |

La clasificación «alto» significa que existen etapas relacionadas, no que exista contenido publicado suficiente. La disponibilidad académica se debe medir por lecciones revisadas y evaluaciones funcionales, no por títulos.

## 6. Recomendación de pilotos

Recomiendo diseñar primero tres rutas piloto:

1. **Frontend Developer:** etapas 0, 2–5, 11–13, 17–19 y 32.
2. **Backend Developer:** fundamentos 0–10, etapa 13, una rama principal entre 14/15/16, etapas 17–20 y 32.
3. **Ciberseguridad — Fundamentos y ramas:** fundamentos 0–10, etapa 20–22 y una especialización posterior elegida (AppSec, Blue Team, evaluación ofensiva autorizada, cloud o análisis).

Estas tres se eligen por correspondencia con el currículo existente. No están listas para activarse. El contenido académico de las etapas debe desarrollarse y aprobarse antes de mostrarlas como rutas disponibles.

La ruta **ASCENSO integral** se mantiene siempre como opción principal, sin duplicar el trabajo de las especializaciones.

## 7. Reglas para convertir esta matriz en datos de producto

Antes de importar rutas:

1. Resolver cada etapa/módulo citado contra la base de datos real por identificadores estables, no por títulos sueltos.
2. Verificar que cada paso respeta prerrequisitos oficiales.
3. Definir si la etapa completa o solo determinados módulos/lecciones pertenecen a la ruta.
4. Identificar contenidos compartidos para evitar duplicación.
5. Asignar un responsable editorial, objetivos medibles y criterios de cierre.
6. Registrar brechas como cursos nuevos o ampliaciones explícitas, sin insertarlas silenciosamente en ASCENSO.
7. Validar que los recursos estén aprobados y publicados.
8. Versionar la ruta y ejecutar pruebas de progreso compartido, matrícula, desbloqueo y recompensas.

## 8. Conclusión

ASCENSO 3.1 ofrece una base especialmente fuerte en fundamentos, ingeniería de software, desarrollo web/backend e itinerarios de ciberseguridad. Permite diseñar rutas profesionales sin reemplazar el currículo maestro.

Las brechas más claras están en analítica/ciencia de datos, desarrollo móvil y videojuegos. Estas áreas requieren contenido específico adicional, no solo reorganizar etapas existentes.

**Decisión recomendada:** avanzar con la auditoría de cobertura y la definición detallada de tres rutas piloto, pero mantener todas las rutas en estado planificado hasta completar el contenido, las evaluaciones y la revisión editorial. Esta matriz es el mapa inicial para hacerlo de forma verificable.

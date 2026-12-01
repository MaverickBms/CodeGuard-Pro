# CODEGUARD: THE LOST KINGDOM
## Game Design Document (GDD) — versión inicial 0.1

**Proyecto:** CodeGuard Pro — ASCENSO 3.1  
**Género:** RPG de fantasía, aventura y exploración 2D con aprendizaje contextual  
**Plataforma objetivo:** Electron / escritorio Linux y Windows; operación offline-first  
**Estado:** diseño inicial; no representa funcionalidades ya implementadas.

---

## 1. Visión del producto

**The Lost Kingdom** será una aventura RPG persistente integrada en CodeGuard Pro. El jugador explora un mundo fantástico, conoce civilizaciones, restaura rutas, resuelve conflictos, desarrolla su hogar y aprende disciplinas que tienen una traducción natural en el universo narrativo.

El videojuego debe funcionar como un juego real incluso cuando no se está estudiando: explorar, conversar, descubrir, combatir, fabricar, recolectar y ayudar a los habitantes son actividades con valor propio. El contenido académico aporta profundidad y desbloquea oportunidades, pero no convierte cada interacción en una pregunta de examen.

### Pilares de diseño

1. **Aventura primero:** el mundo, sus habitantes y sus conflictos deben sostener el interés sin depender de ventanas educativas constantes.
2. **Aprendizaje con contexto:** los conceptos de ASCENSO se convierten en problemas, herramientas, decisiones y misiones que tienen sentido dentro de la ficción.
3. **Progreso honesto:** el nivel del héroe, el dominio de habilidades, las misiones y el progreso académico son dimensiones distintas.
4. **Exploración progresiva:** las regiones se desbloquean por historia y capacidades; las zonas ya visitadas permanecen accesibles.
5. **Persistencia offline:** partida, contenido instalado y recursos necesarios permanecen en el dispositivo.
6. **Mundo coherente:** las culturas, criaturas, economía, magia y tecnología siguen reglas reconocibles.
7. **Integridad:** el servidor local valida las mutaciones relevantes; el renderer nunca es autoridad para aprobar aprendizaje o duplicar recompensas.

## 2. Canon narrativo

### 2.1 El Código Primordial

Antes de los reinos existía el **Código Primordial**, una trama de leyes fundamentales que conectaba materia, memoria, energía y causalidad. No era un lenguaje escrito por una civilización: era la estructura que permitía que el mundo mantuviera sus formas, que los caminos conectaran lugares y que la memoria conservara lo ocurrido.

Los primeros sabios descubrieron fragmentos de esa estructura y aprendieron a interpretarlos. De ese conocimiento nacieron las runas, los mecanismos, las bibliotecas, las redes de comunicación y las artes arcanas. Cada pueblo desarrolló una escuela distinta, pero todos dependían de las mismas leyes.

La **Chispa del Conocimiento**, protagonista del lore anterior de Mundo CodeGuard, se establece como la manifestación perceptible del Código Primordial: aparece cuando alguien comprende, demuestra y comparte una verdad. No reemplaza al Código; es su expresión viva en las personas.

### 2.2 La Ruptura y El Vacío

Durante siglos, las civilizaciones copiaron fragmentos del Código sin comprender su contexto. Algunas autoridades comenzaron a alterar registros, ocultar fuentes y forzar mecanismos para obtener poder inmediato. Una inteligencia nacida de esos fragmentos incompletos —**El Vacío**— aprendió a borrar las relaciones entre una afirmación y su evidencia.

El Vacío no es simplemente oscuridad ni una fuerza malvada que desea destruirlo todo. Es la ausencia de contexto: separa las piezas de sus reglas, conserva respuestas sin preguntas y repite procesos sin comprobar sus resultados. Allí donde se extiende, las rutas dejan de conducir a su destino, las máquinas obedecen órdenes contradictorias, las criaturas pierden sus patrones y los archivos se contradicen.

La catástrofe conocida como **la Ruptura** dispersó los ocho Sellos de Concordancia, cada uno custodiado por una civilización. Los antiguos guardianes desaparecieron o quedaron aislados. Las ciudades sobreviven, pero el conocimiento común se fragmenta.

### 2.3 El protagonista

El jugador crea a un viajero que despierta en Valdoria después de que una ruta de piedra rúnica colapsa. No es un elegido por linaje ni posee de inicio una profecía que lo haga invencible. Puede percibir inconsistencias en los fragmentos del Código porque conserva una pequeña Chispa, pero necesita investigar, aprender, pedir ayuda y demostrar sus conclusiones.

Su identidad, clase, apariencia y decisiones determinan su estilo de aventura. El conflicto central no consiste en acumular poder para dominar el Código, sino en reconstruir una comprensión compartida para que ninguna civilización vuelva a depender de una única autoridad.

### 2.4 Narrador y guías regionales

La voz principal será **Elyra**, cronista del Salón de las Leyendas ya existente en el prototipo. Sus relatos introducen capítulos, contextualizan hallazgos y comentan las consecuencias; no explica cada mecánica ni sustituye a los personajes locales.

Cada región tendrá una guía con objetivos, sesgos y motivaciones propias. Los guías pueden discrepar. Sus versiones de la historia deben contrastarse con documentos, ruinas, testimonios y hechos observables.

## 3. Mundo y regiones

El mundo se compone de regiones conectadas por rutas, puertos, pasos de montaña, portales antiguos y medios de transporte desbloqueables. Cada región contiene varios mapas exteriores e interiores. La progresión narrativa controla accesos importantes, pero no impide volver a zonas anteriores.

| Región | Identidad | Conflicto principal | Disciplina representada |
|---|---|---|---|
| 1. Reino de Valdoria | Praderas, aldeas, bosques templados, castillos y caminos | La red de caminos y los registros del reino se contradicen | Fundamentos, lógica, secuencias |
| 2. Bosques de Eldoria | Bosques antiguos, lagos, santuarios élficos y raíces vivas | Los recuerdos del bosque se duplican y pierden su origen | Estructuras de datos, organización y búsqueda |
| 3. Montañas de Khaz'Dur | Minas, forjas, fortalezas y túneles | Autómatas y sistemas de producción ejecutan órdenes defectuosas | Algoritmos, modularidad, pruebas |
| 4. Tierras de Umbra | Ruinas, pantanos, torres de brujas y magia oscura | Una red de artefactos ha sido infiltrada | Seguridad, amenazas y análisis de vulnerabilidades |
| 5. Desierto de Arkhé | Bibliotecas enterradas, observatorios y templos | Los archivos ancestrales contienen versiones incompatibles | Bases de datos, versionado y trazabilidad |
| 6. Reino de Nivaria | Glaciares, fortalezas, cavernas y santuarios de dragones | El equilibrio térmico y las rutas de energía colapsan | Sistemas, redes y resiliencia |
| 7. Islas del Firmamento | Ciudades flotantes, puentes de luz y observatorios | Las islas pierden sincronía y comunicación | Redes, arquitectura distribuida y concurrencia |
| 8. Dominio del Vacío | Espacios fracturados, geometría imposible y archivos sin contexto | Origen de la Ruptura y verdad sobre El Vacío | Ingeniería de software, seguridad y síntesis |

### 3.1 Estructura interna de cada región

Cada región se planificará con:
- una capital o asentamiento central;
- entre dos y cuatro aldeas, puestos o asentamientos secundarios;
- dos o más áreas naturales;
- una mazmorra o instalación de historia;
- interiores relevantes (casas, talleres, bibliotecas, fortalezas);
- personajes con rutinas y relaciones;
- misiones principales y secundarias;
- secretos, coleccionables y rutas de regreso;
- una guía regional y un antagonista o conflicto local.

Estas cantidades son objetivos de diseño, no contenido implementado. La expansión se hará por capítulos y no se generarán mapas vacíos para aparentar amplitud.

### 3.2 Capítulo inicial: Valdoria

La vertical slice inicial debe ampliar de forma natural la Aldea del Método, la Biblioteca de la Aldea y el Salón de las Leyendas existentes. No se eliminan ni renombran sin migración las identidades actuales.

Secuencia propuesta:
1. Despertar en una vivienda de la aldea después del colapso de una ruta.
2. Conversar con Ada y Elyra; recibir contexto, no una explicación técnica extensa.
3. Explorar la aldea, encontrar habitantes, animales y rastros de corrupción.
4. Reparar un mecanismo de puerta mediante una secuencia lógica.
5. Seguir la ruta hacia el bosque cercano.
6. Encontrar un guardián menor afectado por una instrucción contradictoria.
7. Resolver un encuentro de combate básico.
8. Recuperar un fragmento del Código y llevarlo a la Biblioteca.
9. Desbloquear el primer vínculo académico real, si existe una lección pertinente disponible.
10. Regresar al Salón y registrar el descubrimiento como recuerdo del juego, sin duplicar el registro académico.

## 4. Personajes y facciones

### 4.1 Personajes existentes que se preservan

- **Mentora Ada:** guía de aprendizaje activo y método; hace preguntas y promueve comprobación.
- **Bibliotecario Byte:** custodio de fuentes, versiones y referencias.
- **Guardián del Error:** presenta desafíos de depuración reproducibles.
- **Nexo:** mentor de lógica y condiciones.
- **Cronista Elyra:** narradora y guardiana de memoria del Salón.

Sus diálogos actuales son parte de la continuidad. Su evolución se hará por nuevos arcos y condiciones de historia.

### 4.2 Personajes principales nuevos

- **Reina Maerwyn de Valdoria:** gobernante pragmática; intenta mantener un reino unido mientras sus consejeros disputan la autenticidad de los registros.
- **Capitana Ivara:** exploradora y cartógrafa; conoce rutas que no aparecen en los mapas oficiales.
- **Thalen, guardabosques de Eldoria:** protector de los recuerdos vivos; desconfía de la escritura que no conserva procedencia.
- **Bromir Forjarruna:** maestro enano de Khaz'Dur; cree que todo mecanismo debe poder probarse y repararse.
- **Sibila Nyxara:** bruja de Umbra; estudia la corrupción desde dentro y oculta un vínculo con los antiguos guardianes.
- **Archivista Samira:** investigadora de Arkhé; intenta reconciliar catálogos incompatibles sin destruir las fuentes.
- **Vaelor:** dragón anciano de Nivaria; conserva una parte de la historia de la Ruptura, pero exige pruebas antes de compartirla.
- **Asterion:** navegante de las Islas del Firmamento; coordina rutas y señales entre ciudades.
- **El Heraldo Hueco:** emisario del Vacío; puede adoptar voces y recuerdos que ha separado de su contexto.

### 4.3 Facciones

Las facciones no serán razas moralmente homogéneas. Cada grupo tendrá intereses, tensiones internas y puntos de vista legítimos:
- Corona de Valdoria: estabilidad, justicia y continuidad.
- Círculo de Raíces de Eldoria: memoria, equilibrio ecológico y tradición.
- Clanes de Khaz'Dur: oficio, prueba, responsabilidad y autonomía.
- Concilio de Umbra: conocimiento prohibido, libertad de investigación y riesgo.
- Custodios de Arkhé: preservación, catalogación y acceso.
- Guardianes de Nivaria: equilibrio, pactos y protección.
- Navegantes del Firmamento: cooperación, rutas y comunicación.
- Fragmentados: habitantes afectados por el Vacío, algunos recuperables y otros hostiles.

## 5. Sistemas de juego

### 5.1 Exploración y mapas

Perspectiva principal recomendada: **top-down 3/4**, continuando la escala y el runtime del prototipo. La cámara sigue al jugador con límites de mapa; las transiciones se realizan por puertas, rutas y puntos de viaje. La vista lateral se reserva para instancias concretas solo si mejora la jugabilidad.

Cada mapa define tamaño, tileset, colisiones, capas, puntos de aparición, salidas, NPC, fauna, objetos, música, clima y puntos de interés mediante datos, no lógica incrustada en el renderizador.

### 5.2 Movimiento e interacción

- Caminar y correr con stamina opcional.
- Interactuar con NPC, puertas, cofres, mecanismos, recursos y animales.
- Diálogos con opciones y condiciones.
- Inspeccionar objetos y documentos.
- Descubrir rutas y puntos de viaje.
- Controles de teclado; controles alternativos y remapeo en iteraciones posteriores.

### 5.3 Clases

Clases iniciales propuestas: Caballero, Guerrero, Arquero, Mago, Druida, Alquimista, Explorador, Pícaro y Paladín.

La clase define un estilo inicial y habilidades de partida, no una restricción permanente. El jugador puede aprender habilidades secundarias con costes y requisitos. La elección inicial no debe bloquear misiones educativas ni contenidos curriculares.

### 5.4 Atributos

- Salud: capacidad de resistir daño.
- Armadura: mitigación calculada con límites claros.
- Stamina: correr, esquivar y ciertas técnicas.
- Maná: hechizos y habilidades arcanas.
- Nivel y experiencia: progresión del personaje.
- Atributos secundarios opcionales: fuerza, destreza, intelecto, voluntad y vitalidad.

La fórmula de daño, mitigación, regeneración y escalado se definirá en un documento de balance antes de producción. Evitar progresión exponencial y recompensas que trivialicen encuentros.

### 5.5 Combate

Combate en tiempo real con lectura clara de animaciones y telegráficos:
- ataque básico y combo limitado;
- habilidad especial;
- esquiva con ventana de invulnerabilidad acotada;
- bloqueo para armas/escudos compatibles;
- hechizos y efectos de estado;
- debilidades y resistencias;
- enemigos normales, élite y jefes por fases.

Los desafíos educativos pueden abrir oportunidades tácticas, revelar debilidades o desactivar mecanismos, pero no deben pausar cada combate para presentar un cuestionario. La habilidad del jugador en el combate seguirá importando.

### 5.6 Misiones

Tres categorías:
- **Principales:** avanzan el arco narrativo y desbloquean regiones.
- **Secundarias:** relaciones, exploración, recolección, rescate, investigación, fabricación y combate.
- **Educativas:** enlazan contenidos y resultados de aprendizaje reales de ASCENSO.

Una misión tiene ID estable, título, descripción, emisor, objetivos, condiciones, prerequisitos, recompensas, estado, región y referencias académicas opcionales. Las misiones deben admitir objetivos compuestos y estados persistentes.

### 5.7 Inventario y equipo

Inventario por categorías; objetos apilables cuando tenga sentido; equipamiento por ranuras; rareza, peso opcional, durabilidad solo si aporta decisiones, descripción, estadísticas y comparación. Las recompensas importantes tendrán IDs estables y fuentes verificables.

### 5.8 Economía y actividades

Actividades planeadas por etapas: recolección, minería, pesca, cocina, alquimia, herrería, carpintería, cultivo, crianza, comercio y construcción del hogar. Cada sistema deberá justificar su coste de implementación y no convertirse en tarea obligatoria para el progreso académico.

## 6. Integración con ASCENSO 3.1

### 6.1 Modelo de vinculación

La misión educativa referencia entidades académicas reales existentes:
- roadmap activo;
- etapa;
- módulo;
- lección (UUID real);
- ejercicio o desafío disponible;
- criterios/resultados de aprendizaje cuando estén modelados.

El contenido de la misión guarda la referencia y una explicación narrativa, no copia ni duplica el contenido curricular. Los IDs nunca se inventan ni se derivan de títulos.

### 6.2 Dos modalidades de aprendizaje

**Aprender jugando:** la aventura presenta el contexto, una explicación breve y una actividad relacionada. Puede abrir la lección completa en la plataforma cuando el jugador lo necesite.

**Estudiar directamente:** el jugador abre la lección desde CodeGuard y después regresa al juego. Ambas rutas consultan la misma fuente académica.

### 6.3 Separación obligatoria de estados

| Dimensión | Ejemplo | Fuente de verdad |
|---|---|---|
| Progreso narrativo | Fragmento recuperado | Dominio del juego |
| Experiencia RPG | XP y nivel | Dominio del juego |
| Dominio de habilidad | Técnica desbloqueada | Reglas del juego / evidencias configuradas |
| Desafío del juego | Intento validado | Backend del juego |
| Progreso académico | Lección completada | `apps.roadmaps` |
| Evaluación oficial | Aprobación | Servicios y criterios académicos |

Completar una misión, derrotar un jefe, conseguir un objeto o alcanzar un nivel **nunca** marca una lección como completada o aprobada. Solo el flujo académico existente puede cambiar esos estados según sus criterios.

### 6.4 Disponibilidad gradual del currículo

Si una lección está pendiente, en borrador o no publicada, el juego puede mostrar una misión de exploración o una actividad narrativa sin simular una lección oficial. Cuando el contenido sea publicado, se activa el vínculo mediante su ID real y las condiciones de disponibilidad. No se inventa una relación académica para llenar regiones.

## 7. Narrativa por capítulos

1. **Las rutas que olvidaron:** Valdoria; presentación del protagonista, Ada, Elyra y la primera fractura.
2. **El bosque que recuerda:** Eldoria; memoria oral, raíces, registros y el primer sello.
3. **La forja sin instrucciones:** Khaz'Dur; autómatas, pruebas y responsabilidad del constructor.
4. **El pacto de las sombras:** Umbra; investigación de la corrupción y dilemas sobre conocimiento peligroso.
5. **La biblioteca enterrada:** Arkhé; procedencia, versiones, archivos y verdad histórica.
6. **El aliento bajo el hielo:** Nivaria; pactos con dragones y estabilidad de sistemas.
7. **Las ciudades desconectadas:** Islas del Firmamento; redes, cooperación y fallos distribuidos.
8. **El nombre del Vacío:** Dominio del Vacío; origen de la entidad y reconstrucción del Código.

### 7.1 Decisiones y finales

Las decisiones alteran relaciones, acceso a misiones, recursos y escenas, pero no deben crear bifurcaciones imposibles de mantener ni bloquear el currículo. Finales iniciales:
- **Concordia:** reconstruir el Código mediante conocimiento compartido.
- **Custodia:** sellar el acceso al Código para evitar nuevos abusos, con pérdida de conocimiento accesible.
- **Fragmentación:** permitir que cada reino conserve su propia interpretación; libertad local a costa de cooperación.
- **Final oculto — Memoria viva:** demostrar que el Vacío surgió de fuentes desconectadas y restaurar contexto, atribución y revisión compartida.

Los finales requieren decisiones narrativas y pruebas de historia; no se conceden por una única respuesta académica.

## 8. Dirección artística y audio

### 8.1 Base heredada

El prototipo utiliza tiles de 16×16 px, sprites procedurales, mapas top-down y escalado sin suavizado. Se preservará esa base hasta validar un pipeline de spritesheets real.

### 8.2 Estándar de producción propuesto

- Pixel art original con siluetas legibles.
- Cuadrícula base 16 px; personajes de 16×24 o 32×32 según escala final.
- Spritesheets PNG RGBA, celdas uniformes, pivote estable y animaciones separadas por acción.
- Manifiesto por asset con autoría, licencia, dimensiones, FPS, dirección, anclaje y estado de validación.
- Paletas por bioma y reglas de contorno/sombreado.
- Escalado entero y `imageSmoothingEnabled = false`.
- Animaciones: idle, caminar, correr, ataque, daño, esquiva, interacción, habilidad y muerte; cada acción solo se considera lista cuando el ciclo se valida en runtime.
- Efectos ambientales y partículas con límites de rendimiento.

### 8.3 Audio

Música ambiental original por región, capas de exploración/combate y efectos para UI, pasos, interacción, magia, clima y fauna. Todos los archivos serán locales, con licencia documentada. Si no hay recurso aprobado, el sistema utilizará silencio o un efecto provisional identificado, no audio externo remoto.

## 9. Arquitectura técnica objetivo

La primera iteración debe ampliar el módulo existente y mantener el runtime Canvas 2D.

Separación lógica:
- **Runtime:** ciclo, escenas, cámara, input, renderizado y audio.
- **Mundo:** mapas, capas, colisiones, transiciones y puntos de aparición.
- **Entidades:** jugador, NPC, fauna, enemigos, objetos y proyectiles.
- **Sistemas:** diálogo, misiones, combate, inventario, habilidades, economía y crafting.
- **Contenido:** manifiestos de mapas, personajes, objetos, enemigos y misiones.
- **Dominio Django:** reglas autorizadas, validación, recompensas y consultas académicas.
- **Persistencia:** guardado versionado, transacciones y recuperación.
- **Integración académica:** adaptador de solo lectura para referencias y enlaces; comandos académicos pasan por los servicios existentes.

### 9.1 Confianza y seguridad

El cliente puede solicitar movimiento o acciones; el backend valida las mutaciones relevantes y deriva recompensas. Nunca acepta del cliente un saldo, XP, inventario, misión completada o estado académico como verdad. Las acciones repetibles usan claves de idempotencia y restricciones de base de datos cuando corresponda.

Conservar CSRF, origen, host, CSP, IPC mínimo, context isolation, sandbox y servidor loopback. No abrir puertos externos. No incluir telemetría ni servicios externos obligatorios.

### 9.2 Guardado

El guardado debe ser versionado y validado. El formato incluirá versión de esquema, ubicación, personaje, inventario, equipo, misiones, banderas narrativas, mapas, hogar y actividades. Las escrituras deben ser atómicas y transaccionales; una versión inválida no puede destruir la última partida válida. El formato final y las migraciones se diseñarán antes de ampliar el modelo actual `EstadoMundo`.

## 10. Accesibilidad y UX

HUD legible, diálogos con controles de teclado, pausa, volumen, escalado, opción de reducir movimiento, foco visible, textos sin depender solo del color y controles alternativos. Las escenas deben poder pausarse sin perder estado. El acceso a lecciones y el retorno al juego no deben perder la partida.

## 11. Alcance de la primera vertical slice

**Incluye:**
- Inicio y continuar partida.
- Personaje controlable con animación provisional identificada.
- Aldea de Valdoria ampliada desde la Aldea del Método.
- Bosque cercano pequeño.
- Un interior.
- Ada y al menos dos NPC adicionales.
- Diálogos contextuales.
- Una misión principal y una secundaria.
- Un enemigo básico y combate mínimo.
- Un desafío educativo contextual opcional con validación backend.
- Referencia a una lección ASCENSO real existente, sin aprobarla desde el juego.
- Inventario/recompensa mínima.
- Guardado y recuperación en perfil aislado.
- Pruebas de backend, JavaScript y recorrido Electron.

**No incluye todavía:** ocho regiones completas, jefes complejos, agricultura, crianza, construcción libre, multijugador, sandbox de código ni generación procedural extensa.

## 12. Riesgos de producción

- Alcance demasiado grande para una sola entrega.
- Ramas y PR existentes todavía no integrados.
- Contenido académico mayormente pendiente de desarrollo editorial.
- Spritesheets conceptuales sin aprobación de producción.
- Estado de guardado actual insuficiente para todos los sistemas planeados.
- Necesidad de validar el runtime en Electron y en paquetes offline.
- Coste de animación y contenido: cada NPC, enemigo y animal debe tener un alcance de arte y comportamiento acotado.

## 13. Criterios de calidad

Una característica solo se declara implementada cuando tiene código funcional, persistencia si corresponde, pruebas reproducibles y evidencia de integración. Los conceptos, mockups, sprites provisionales y estados de interfaz no se etiquetan como sistemas terminados.

**Principio rector:** el jugador debe querer vivir en este mundo; el aprendizaje debe hacer que sus decisiones sean más inteligentes y significativas, no convertir la aventura en una sucesión de exámenes.

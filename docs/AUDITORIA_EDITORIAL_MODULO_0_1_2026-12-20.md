# Auditoría editorial inicial — módulo 0.1

**Fecha:** 2026-12-20  
**Rama:** `feature/academic-experience-linux`  
**Alcance:** revisión inicial del authoring JSON `apps/roadmaps/data/contenido_academico_0_1.json`, del banco `apps/roadmaps/data/quizzes.json` y de la trazabilidad bibliográfica disponible.  
**Estado:** auditoría en curso; no autoriza publicación.

## 1. Inventario observado

- 8 lecciones en el módulo 0.1.
- Cada lección incluye objetivos, conocimientos previos, introducción, teoría, explicación sencilla, conceptos, aplicaciones, errores frecuentes y evaluación de aprendizaje.
- El authoring contiene ejemplos, ejercicios, fuentes y un recurso audiovisual por lección.
- El quiz del módulo está en estado `borrador` y contiene 15 preguntas de selección única.
- Los ejercicios de respuesta abierta usan en varios casos el evaluador estático `codigo_contiene`; este mecanismo comprueba presencia literal de fragmentos, no calidad semántica ni razonamiento.

## 2. Fuentes verificadas en esta revisión

Se confirmó que las siguientes referencias existen y que los datos bibliográficos principales y sus resúmenes son coherentes con el uso general que se les da:

| Referencia | Resultado de comprobación |
|---|---|
| Roediger & Karpicke (2006), DOI 10.1111/j.1467-9280.2006.01693.x | Artículo real sobre el efecto de evaluación/práctica de recuperación. Los resultados diferencian retención inmediata y demorada; no conviene resumirlos como superioridad universal en cualquier plazo. |
| Karpicke & Blunt (2011), DOI 10.1126/science.1199327 | Artículo real; compara práctica de recuperación con estudio elaborativo mediante mapas conceptuales y reporta ventajas en las condiciones estudiadas. |
| Dunlosky et al. (2013), DOI 10.1177/1529100612453266 | Revisión real de técnicas de aprendizaje. Sustenta la valoración favorable de práctica de recuperación y distribuida, con matices por técnica y contexto. |
| Cepeda et al. (2006), DOI 10.1037/0033-2909.132.3.354 | Metaanálisis real de práctica distribuida. El intervalo óptimo depende de la retención deseada; no respalda un calendario universal fijo. |
| Chi et al. (1989), DOI 10.1207/s15516709cog1302_1 | Artículo real sobre autoexplicaciones al estudiar ejemplos resueltos, con diferencias entre estudiantes que generaban explicaciones y quienes no. |
| Ericsson et al. (1993), DOI 10.1037/0033-295X.100.3.363 | Referencia clásica real sobre práctica deliberada y rendimiento experto. Debe presentarse como marco influyente, no como explicación total de la pericia. |
| Macnamara et al. (2014), DOI 10.1177/0956797614535810 | Metaanálisis real que matiza el alcance de la práctica deliberada; reporta proporciones de varianza explicada distintas por dominio. |
| Facione (1990), ERIC ED315423 | Informe Delphi real sobre consenso experto en pensamiento crítico, habilidades/disposiciones y enseñanza/evaluación. No es una fuente primaria para toda afirmación específica de lógica formal o clasificación documental. |

## 3. Hallazgos editoriales que requieren corrección

### 3.1 Trazabilidad del quiz

Las preguntas 3 y 4 atribuyen a Facione (1990) el respaldo de conceptos que no quedan demostrados por la descripción bibliográfica de esa fuente:

- La pregunta 3 evalúa validez y solidez de argumentos. Debe citar una fuente introductoria de lógica o razonamiento argumentativo que trate explícitamente validez y verdad de premisas.
- La pregunta 4 evalúa qué es una fuente primaria. Debe citar una guía metodológica/documental que defina fuentes primarias y secundarias; el informe Delphi no es la referencia adecuada para esa clasificación.

La pregunta 6 usa Chi et al. (1989) para justificar los límites de las analogías. La referencia sí respalda autoexplicación, pero no se ha confirmado que respalde específicamente la evaluación de analogías; requiere una fuente más directa o reformulación del objetivo.

Las preguntas 13 y 14 citan Wing (2006) para contratos de interfaz e integración entre componentes. El artículo trata pensamiento computacional y descomposición, pero esa atribución específica necesita una fuente de ingeniería de software o una redacción que se limite a descomposición/modularidad.

### 3.2 Evaluadores de respuesta abierta

Los ejercicios que piden «explica», «diseña», «construye una objeción» o «identifica un riesgo» no pueden considerarse evaluados pedagógicamente por el mero hallazgo de palabras como `error`, `fuente`, `repaso`, `contexto`, `evidencia` o `riesgo`.

El evaluador `codigo_contiene` es una comprobación textual determinista. Puede servir como andamiaje o validación de vocabulario, pero no debe otorgar una calificación de calidad argumentativa ni presentarse como evaluación semántica. Hasta disponer de rúbricas y revisión humana, los ejercicios abiertos deben tratarse como práctica formativa no calificada automáticamente, o su resultado debe rotularse claramente como coincidencia de términos.

### 3.3 Vídeos

El enlace de YouTube de «5 consejos para mejorar su pensamiento crítico» muestra en la página accesible el título «5 consejos para mejorar su pensamiento crítico - Samantha Agoos», compatible con el tema. Para los demás siete enlaces, la consulta directa no devolvió metadatos suficientes en esta revisión. Por tanto:

- No se considera verificado el contenido pedagógico completo de ninguno de los ocho vídeos.
- La coincidencia de título/canal/metadatos no demuestra que el contenido cubra los objetivos de la lección.
- Los recursos deben permanecer pendientes de revisión pedagógica y no publicarse por la mera existencia de URL.

### 3.4 Límites del contenido

- «Método Feynman» debe presentarse como una estrategia práctica de explicación/autoexplicación popularizada, no como un protocolo clínico o una técnica con cuatro pasos universalmente validados por un único estudio.
- Los calendarios de 24 horas y una semana deben identificarse como ejemplo ajustable, no como intervalo científicamente óptimo para toda persona o materia.
- La práctica deliberada debe mantener el matiz del metaanálisis de Macnamara et al. (2014): es relevante, pero no explica por sí sola las diferencias de rendimiento.
- La guía de fuentes primarias/secundarias debe distinguir la naturaleza de la fuente según la pregunta de investigación y la disciplina; «primaria» no equivale automáticamente a «mejor».

## 4. Criterios de aceptación antes de publicar

1. Cada afirmación empírica relevante debe tener una fuente que respalde precisamente esa afirmación, no solo una fuente relacionada con el tema general.
2. Cada pregunta del quiz debe tener clave inequívoca, distractores plausibles, retroalimentación explicativa y referencia trazable.
3. Las preguntas que midan lógica, clasificación de fuentes o ingeniería de software deben tener referencias específicas para esos conceptos.
4. Los ejercicios abiertos deben contar con rúbricas observables y no recibir una aprobación semántica mediante coincidencia literal de palabras.
5. Cada vídeo debe revisarse en su contenido real, idioma, duración, accesibilidad y correspondencia con objetivos concretos.
6. La revisión y publicación deben seguir siendo manuales y explícitas. Este documento no cambia estados editoriales ni publica recursos.

## 5. Fuentes de comprobación consultadas

- Roediger & Karpicke (2006): https://doi.org/10.1111/j.1467-9280.2006.01693.x
- Karpicke & Blunt (2011): https://doi.org/10.1126/science.1199327
- Dunlosky et al. (2013): https://doi.org/10.1177/1529100612453266
- Cepeda et al. (2006): https://doi.org/10.1037/0033-2909.132.3.354
- Chi et al. (1989): https://doi.org/10.1207/s15516709cog1302_1
- Macnamara et al. (2014): https://doi.org/10.1177/0956797614535810
- Facione (1990), ERIC: https://eric.ed.gov/?id=ED315423

---
**Nota:** este informe es una primera auditoría de trazabilidad y diseño evaluativo. No sustituye la revisión línea por línea de cada lección ni una visualización completa de los vídeos.

## 6. Correcciones aplicadas durante la auditoría inicial

En commits posteriores al informe inicial:

- Se corrigió la trazabilidad de las preguntas 3, 4, 6, 13 y 14 del quiz: ahora remiten, respectivamente, a un texto abierto de lógica formal, una guía de biblioteca universitaria sobre fuentes primarias/secundarias, la Stanford Encyclopedia of Philosophy sobre razonamiento analógico, una referencia institucional sobre contratos de servicio y el manual de ingeniería de software de NASA sobre requisitos de interfaz.
- Se añadieron a la lección «Pensamiento crítico» las referencias directas de lógica formal y clasificación de fuentes, para que el contenido de la lección también permita consultar la base conceptual.
- El quiz permanece en `borrador`; no se ha publicado ni se ha alterado su estado editorial.

**Commits:** `33aba7c` (trazabilidad del quiz) y `241c351` (referencias directas en la lección).

## 7. Verificación pendiente de esta actualización

Los cambios de contenido se confirmaron en la rama remota, pero al momento de redactar esta sección GitHub no reportaba ejecuciones de workflow ni checks de estado asociados al commit `241c351`. Por tanto, estas modificaciones están publicadas en la rama, pero aún no se consideran validadas por CI.

## 8. Ajustes de precisión en el texto de las lecciones

- En «Aprendizaje activo», se moderó la afirmación sobre recuperar respuestas erróneas: ahora indica que, sin corrección, el error puede mantenerse o reforzarse, y enfatiza la comprobación y retroalimentación.
- En «Método Feynman», se aclara que los cuatro pasos son una rutina didáctica usada en este curso, no un protocolo estandarizado validado como paquete por el estudio de Chi et al. (1989). Se añadieron referencias específicas para el razonamiento analógico y su aplicación didáctica.
- En «Descomposición de problemas complejos», se añadieron referencias institucionales de CMS y NASA para respaldar la explicación de contratos, interfaces, entradas/salidas, errores e integración.

## 9. Corroboración externa de algunos vídeos

La búsqueda documental encontró referencias independientes que corroboran la correspondencia temática de:
- «La Técnica de Feynman» (Sprouts Español): aparece citado con el mismo identificador de YouTube en un recurso de la Universidad Abierta y a Distancia de México.
- «George Polya — Estrategias de Resolución de Problemas»: aparece identificado con ese título, autor y enlace en un recurso educativo de la UNAM.
- «Aprendizaje basado en proyectos explicado por Common Craft»: aparece identificado con el mismo enlace en un documento educativo de la Biblioteca del Congreso Nacional de Chile.

Estas referencias secundarias ayudan a corroborar identidad y pertinencia general, pero **no sustituyen la revisión directa del vídeo completo**. Los ocho recursos permanecen pendientes de revisión pedagógica audiovisual antes de publicarse.



## 10. Rúbrica propuesta para ejercicios abiertos

Se añadió `docs/RUBRICA_EJERCICIOS_ABIERTOS_MODULO_0_1.md` con una rúbrica analítica común de cuatro criterios, rangos orientativos, reglas de uso por tipo de evaluador y rúbricas específicas para tres ejercicios del módulo.

La plantilla es una **propuesta editorial**, no una funcionalidad implementada en el producto. No modifica los evaluadores actuales, no activa revisión humana, no asigna calificaciones y no publica ejercicios. Mientras no exista un flujo persistente de revisión humana, los ejercicios abiertos deben tratarse como práctica formativa y no como dominio evaluado automáticamente.


## 11. Auditoría técnica de ejercicios y evaluadores

Se contrastó el authoring JSON con el adaptador editorial, el comando `contenido_editorial`, los modelos de evaluación y el caso de uso `registrar_intento_ejercicio`.

### 11.1 Comportamiento observado

- Los ocho ejercicios obligatorios usan `respuesta_exacta` y están configurados para poder aportar a la finalización de la lección.
- Los ocho ejercicios complementarios de respuesta abierta usan `codigo_contiene` y tienen `permite_completar_leccion=false`.
- `codigo_contiene` solo cuenta coincidencias literales de fragmentos requeridos/prohibidos. Si encuentra todos los requeridos y ninguno prohibido, el resultado es `criterios_cumplidos`, no `aprobado`; por tanto, no activa el cierre automático de la lección.
- Los intentos sin evaluador activo se guardan como `pendiente_revision`. El código no ejecuta el código del estudiante.
- El importador sincroniza evaluadores por identidad estable del ejercicio, en una transacción, y no publica ejercicios ni recursos audiovisuales nuevos. Los vídeos permanecen no disponibles y pendientes de revisión.

### 11.2 Riesgos y mejoras pendientes

1. **Variantes lingüísticas en respuesta exacta.** Cada ejercicio obligatorio define una única cadena esperada. La comparación normaliza mayúsculas/espacios, pero no sinónimos, tildes opcionales ni paráfrasis. Una respuesta conceptualmente correcta puede quedar como no aprobada. Antes de ampliar el uso, conviene añadir un mecanismo explícito y probado de respuestas aceptadas/alias o una revisión humana para preguntas que admitan formulaciones equivalentes.
2. **Validación del contrato editorial del evaluador.** La validación estructural comprueba que `evaluador` sea un objeto, pero el contrato interno (tipo, configuración, tipos booleanos y claves admitidas) se valida principalmente durante la importación. Además, el sincronizador convierte `permite_completar_leccion` con `bool(...)`; valores no booleanos como cadenas podrían convertirse silenciosamente en `True`. Conviene rechazar esos valores antes de iniciar escrituras y añadir pruebas negativas.
3. **Separación entre ayuda y calificación.** La etiqueta `criterios_cumplidos` debe mostrarse como coincidencia de términos, nunca como nota, dominio conceptual o aprobación. La retroalimentación debe explicar que no se ha evaluado la calidad de la respuesta.
4. **Cobertura de pruebas de integración.** Antes de activar el flujo para más módulos, añadir pruebas del comando editorial que cubran tipo de evaluador desconocido, configuración mal formada, booleano inválido, asociación por clave estable, reimportación idempotente y rollback total ante cualquier error.
5. **Rúbrica aún no operativa.** La rúbrica documentada en la sección 10 sigue siendo una propuesta. No existe aquí evidencia de una cola de revisión humana, estados de corrección, identidad del revisor ni historial de calificación por criterio.

### 11.3 Decisión editorial

El diseño actual es aceptable como piloto limitado y no publicado si se comunica con precisión: los ejercicios exactos son comprobaciones cerradas de respuesta; los ejercicios abiertos son práctica formativa con comprobación de vocabulario; y los vídeos continúan pendientes. No se recomienda presentar estos ocho ejercicios como evaluación integral de competencias ni habilitar el cierre automático mediante coincidencias textuales.

**Alcance de esta revisión:** inspección estática del código y de los documentos remotos de la rama. No equivale a ejecutar la suite Django ni a verificar el comportamiento en una base de datos real. Las mejoras de validación y las pruebas indicadas siguen pendientes.


## 12. Segunda búsqueda de corroboración audiovisual

Se repitió la búsqueda por identificador exacto de YouTube y se abrieron los enlaces disponibles. El resultado permite elevar la corroboración documental de algunos recursos, pero no certificar su contenido completo:

- **Aprendizaje activo:** el identificador `oMPQNOD-2fo` aparece asociado al título «El método de aprendizaje activo» en una referencia bibliográfica de CEAAMER y está incrustado en un recurso educativo sobre aprendizaje activo. Esto corrobora título y pertinencia general, no la calidad ni cobertura completa del vídeo.
- **Pensamiento crítico:** la página de YouTube accesible devuelve el título «5 consejos para mejorar su pensamiento crítico - Samantha Agoos», coherente con el objetivo general. No se obtuvo transcripción ni reproducción completa.
- **Método Feynman:** el identificador `inZe9kW5djI` aparece citado en un fascículo de técnicas didácticas de la Universidad Abierta y a Distancia de México con el título «La Técnica de Feynman» y atribución a Sprouts Español.
- **Resolución de problemas:** el identificador `odXMHOhcmQA` aparece en un recurso de CUAIEED-UNAM como «George Pólya - Estrategias de Resolución de Problemas», con descripción explícita de su relación con el método de Pólya.
- **Aprendizaje basado en proyectos:** el identificador `yMl2qlc6Fjc` aparece en un documento de la Biblioteca del Congreso Nacional de Chile y en otras referencias educativas bajo el título «Aprendizaje basado en proyectos explicado por Common Craft».

Para los enlaces de repetición espaciada, práctica deliberada y descomposición de problemas no se obtuvo corroboración documental independiente suficiente en esta búsqueda. Los ocho vídeos siguen pendientes de revisión audiovisual directa: no se verificaron íntegramente su secuencia, exactitud, idioma hablado/subtítulos, duración actual ni correspondencia con cada objetivo. No se cambia ningún estado de revisión o disponibilidad.


## 13. Endurecimiento del contrato de evaluadores

En la rama se implementó una primera corrección técnica:

- El adaptador editorial ahora valida los tipos admitidos (`respuesta_exacta` y `codigo_contiene`) y rechaza propiedades/configuraciones desconocidas.
- Los indicadores `permite_completar_leccion`, `sensible_mayusculas` y `normalizar_espacios` requieren booleanos reales; no se aceptan cadenas o enteros como sustitutos.
- `respuesta_exacta` requiere una respuesta esperada de texto no vacío.
- `codigo_contiene` requiere una lista no vacía de fragmentos requeridos y valida los fragmentos como texto.
- El comando de importación repite las comprobaciones críticas antes de sincronizar configuraciones, y deja de convertir valores arbitrarios con `bool(...)`.
- Se añadieron pruebas de esquema para contratos válidos, tipo desconocido/no textual, claves extra, booleanos inválidos, lista requerida vacía y fragmentos no textuales.

**Pendiente de verificación:** los cambios están en la rama remota, pero esta sesión no dispone de un checkout ejecutable del proyecto. GitHub no reporta workflows ni checks para el HEAD actualizado. Por ello, las pruebas añadidas no se consideran ejecutadas y no se declara CI verde. Antes de ampliar la importación editorial a otros módulos debe ejecutarse la suite Django y revisar cualquier incompatibilidad detectada.

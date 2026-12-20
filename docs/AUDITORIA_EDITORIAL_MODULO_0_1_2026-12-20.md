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

# Presentación editorial del contenido de las lecciones

## Diagnóstico

La plantilla de estudio trataba los campos académicos como texto con saltos de línea mediante el filtro `linebreaks`. El contenido editorial contiene sintaxis Markdown (encabezados, listas, énfasis, enlaces y bloques de código), por lo que los caracteres de formato se imprimían literalmente en la página.

## Implementación

- Se incorporó un filtro de plantilla `render_lesson_markdown` basado en Python-Markdown.
- Se habilitaron encabezados, listas, énfasis, citas, tablas y bloques de código cercados.
- El HTML generado pasa por Bleach con una lista explícita de etiquetas, atributos y protocolos permitidos. No se confía en HTML arbitrario almacenado en el contenido.
- Se aplicó el renderizado a objetivos, teoría, explicación sencilla, contexto y explicación de ejemplos, enunciados e instrucciones de ejercicios.
- Se añadieron estilos editoriales para jerarquía de títulos, párrafos, listas, citas, tablas, enlaces y código, con adaptación móvil.
- Se añadieron pruebas para conversión Markdown, contenido malicioso y renderizado de la vista.

## Dependencias

Se fijaron `Markdown==3.9` y `bleach==6.2.0` en `requirements.txt` para mantener la conversión local y compatible con el enfoque offline-first.

## Alcance y validación

La transformación es de presentación: no modifica los textos académicos ni los snapshots publicados. La ejecución de la suite Django y la inspección visual en navegador/Electron deben completarse en el entorno local antes de considerar cerrada la validación.

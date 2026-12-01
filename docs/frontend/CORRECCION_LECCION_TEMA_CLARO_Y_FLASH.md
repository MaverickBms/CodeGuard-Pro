# Corrección de la vista de lección y del tema claro

## Problemas corregidos

- La plantilla coloca el índice de la lección antes del contenido en el DOM. La cuadrícula anterior asignaba la primera columna amplia al índice y la columna estrecha al contenido, invirtiendo la jerarquía visual.
- El tema claro utilizaba superficies coral muy saturadas y un fondo cálido demasiado intenso. Se sustituyó su tratamiento efectivo por una combinación editorial de marfil, piedra cálida, terracota apagada y verde salvia.
- El documento declaraba el tema claro por defecto y esperaba a un script diferido para leer la preferencia guardada. Esto podía mostrar brevemente estilos claros antes de aplicar el tema seleccionado.

## Solución aplicada

- La columna principal de lectura ocupa ahora el espacio amplio y el índice se mantiene como riel lateral secundario en escritorio.
- En pantallas estrechas, el índice pasa debajo del contenido para no desplazar la lectura.
- El tema claro usa superficies marfil, fondos neutros, texto carbón y acentos terracota/salvia, con estados de controles y botones coherentes.
- Se añadió `static/js/theme-bootstrap.js`, cargado de forma síncrona antes de las hojas CSS, para aplicar la preferencia guardada al elemento raíz antes del primer renderizado.
- Se eliminó el atributo claro fijo del `body`; la vista de lección consulta el tema desde `html[data-theme]` y no depende de que el script diferido haya actualizado el body.
- Se eliminaron las transiciones de color de fondo y texto de los tokens generales para evitar interpolaciones de paleta al cambiar de tema. Se conservan transiciones discretas de movimiento, sombra y borde.

## Verificación

Se ampliaron las pruebas estáticas de `apps/core/tests/test_theme_techniques.py` para cubrir la jerarquía de la vista de lección, la nueva paleta y el orden de inicialización del tema.

La validación visual en navegador/Electron y la ejecución de la suite Django deben realizarse en el entorno local del proyecto; estos cambios remotos no implican que esas pruebas se hayan ejecutado.

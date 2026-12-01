# CodeGuard Pro — Sistema visual 2.0

## Objetivo

Elevar la calidad visual de la aplicación sin sustituir su arquitectura Django/Electron, romper el modo offline-first ni eliminar los doce ambientes visuales existentes.

La implementación se organiza como una capa final de diseño: conserva los estilos y componentes heredados, pero centraliza las decisiones visuales nuevas en `static/css/visual-system.css`.

## Principios

- **Identidad por tema:** cada ambiente cambia más que la paleta; define familias tipográficas preferidas, geometría, superficies, sombras, fondos, navegación y comportamiento de tarjetas.
- **Coherencia de producto:** navegación, controles, formularios, foco y jerarquía mantienen patrones comunes para que la aplicación siga siendo fácil de aprender.
- **Offline-first:** no se cargan fuentes, scripts ni imágenes desde servicios externos. Las familias tipográficas son pilas locales con alternativas del sistema operativo.
- **Accesibilidad:** foco visible, contraste reforzado en el tema correspondiente y respeto por `prefers-reduced-motion`.
- **Mejora incremental:** la capa nueva se carga después de las hojas anteriores para evitar una reescritura arriesgada de toda la cascada.

## Dirección artística de los doce temas

| Tema | Dirección visual |
|---|---|
| Claro | Editorial humanista, composición aireada y papel cálido. |
| Oscuro | Workspace premium, profundidad y superficies nocturnas. |
| Alto contraste | Interfaz funcional, bordes fuertes y foco inequívoco. |
| Retro Pixel | Terminal 8/16-bit, geometría cuadrada y contornos duros. |
| Cyberpunk | HUD neón, diagonales y energía tecnológica. |
| Fantasía | Códice, pergamino y tipografía clásica de aventura. |
| Ciencia ficción | Panel orbital, retícula técnica y precisión. |
| Guerrero | Forja industrial, placas resistentes y bronce. |
| Mago | Observatorio arcano, lavanda y capas etéreas. |
| Pícaro | Sigilo, superficies mates y acentos de bosque. |
| Paladín | Santuario luminoso, proporciones ceremoniales y oro. |
| Mago oscuro | Grimorio gótico, profundidad y ornamento violeta. |

## Componentes y pantallas cubiertos

- Shell de navegación, barra lateral, cabecera y pie.
- Tarjetas, botones, campos y estados de foco.
- Panel principal y tarjetas KPI.
- Roadmap y tarjetas de etapas.
- Lectura de lecciones y bloques de contenido.
- Perfil de gamificación.

## Movimiento

Las animaciones de entrada y atmósfera se limitan a contextos donde aportan orientación o profundidad. La media query `prefers-reduced-motion: reduce` desactiva las animaciones y reduce las transiciones para respetar la preferencia del sistema.

## Tipografía y distribución

Las pilas tipográficas priorizan fuentes locales y genéricas; el aspecto exacto puede variar según las fuentes instaladas en cada sistema operativo. No se incorpora una fuente web porque eso introduciría una dependencia externa incompatible con el objetivo offline-first. Si se decide empaquetar archivos tipográficos en una fase posterior, cada archivo deberá tener licencia redistribuible comprobada y atribución documentada.

## Validación

El contrato de frontend se protege con pruebas Django que comprueban:
- presencia de los doce selectores temáticos;
- respeto por movimiento reducido;
- orden de carga de la capa visual;
- ausencia de dependencias tipográficas remotas.

La validación automatizada completa y la inspección en ejecución deben confirmarse en un entorno con dependencias instaladas y con GitHub Actions operativo.

## Comportamiento adaptable

- En escritorio se conserva el ancho de navegación habitual.
- En tablet se mantiene la barra lateral completa para no ocultar etiquetas ni forzar el uso de iconos sin texto.
- En móvil la navegación se convierte en un drawer lateral con fondo de cierre, sin reservar espacio horizontal al contenido principal.
- Se conserva el estado de colapso de escritorio y el mecanismo de apertura/cierre móvil existentes.

## Contrato automatizado añadido

La suite de contrato ahora comprueba también que cada uno de los doce temas declara sus propios tokens tipográficos y de superficie, y que los breakpoints mantienen la navegación correcta en tablet y móvil. Estas pruebas están añadidas al proyecto, pero no se consideran ejecutadas hasta que CI o el entorno local las reporte como satisfactorias.

# Técnicas de diseño por tema — CodeGuard Pro

## Objetivo
Cada uno de los doce temas utiliza una técnica principal distinta. La técnica modifica el lenguaje visual y la interacción sin eliminar controles, rutas, contenido académico ni alternativas accesibles.

| Tema | Técnica | Aplicación |
|---|---|---|
| Claro | Minimalismo | Espacio en blanco, jerarquía editorial y superficies sobrias. |
| Oscuro | Dark Mode First | Capas oscuras diferenciadas y contraste de lectura. |
| Alto contraste | Diseño inclusivo y accesible | Tipografía ampliada, foco visible y objetivos táctiles grandes. |
| Retro Pixel | Atomic Design | Gramática consistente para botones, campos, badges y tarjetas. |
| Cyberpunk | Neobrutalismo | Contornos marcados, sombras sólidas y geometría expresiva. |
| Fantasía | Divulgación progresiva | Elementos HTML details/summary revelan información secundaria cuando se solicita; el contenido esencial sigue visible. |
| Ciencia ficción | Glassmorfismo | Superficies translúcidas con desenfoque y alternativa sin backdrop-filter. |
| Guerrero | Diseño impulsado por gestos | Rieles con scroll-snap y gestos nativos; no se elimina ninguna acción mediante botones. |
| Mago | Microinteracciones | Respuesta breve a hover, foco y pulsación; respeta movimiento reducido. |
| Pícaro | Diseño centrado en el pulgar | Controles de mayor tamaño y acciones inferiores en pantallas pequeñas. |
| Paladín | Bento UI | Cuadrícula de información modular y adaptable. |
| Mago oscuro | Gamificación | Progreso, hitos y estados de recompensa con identidad visual propia. |

## Correcciones transversales
- Contenedor de lectura limitado y centrado, con gutters adaptables.
- Padding interior consistente para paneles, tarjetas, avisos y estados vacíos.
- Escala tipográfica moderada y jerarquía clara de títulos.
- Tablas con desplazamiento horizontal controlado y celdas con espacio suficiente.
- Controles con altura mínima y foco visible.
- Diseño responsive y respeto por prefers-reduced-motion.
- No se agregan fuentes, imágenes, CDN ni solicitudes externas.

## Límites de implementación
Las técnicas de gestos y divulgación progresiva se aplican como mejoras complementarias y no sustituyen botones ni ocultan contenido obligatorio. Para que un elemento use divulgación progresiva debe estar marcado explícitamente con details/summary; esta hoja no transforma automáticamente contenido existente ni modifica su semántica.

# CodeGuard Pro — Rediseño de experiencia 3.0

## Objetivo

La iteración 2.0 era principalmente una capa de estilos sobre la estructura existente. La iteración 3.0 cambia la composición de las pantallas principales para que la mejora sea perceptible en uso real: jerarquía editorial, espacios de lectura, paneles con propósito, navegación más contenida e ilustraciones locales.

## Dirección visual

- Minimalismo funcional: menos ruido, menos bordes decorativos, jerarquía tipográfica clara y espacios generosos.
- Estética de producto profesional: superficies sobrias, tarjetas con información agrupada, navegación discreta y estados visibles.
- Fondos con profundidad moderada: gradientes atmosféricos y retículas muy suaves, sin competir con el contenido.
- Ilustración vectorial propia: recursos SVG locales, escalables y sin solicitudes a servicios externos.
- Coherencia entre temas: la estructura y legibilidad se mantienen; los tokens de cada tema conservan su identidad cromática.

## Pantallas intervenidas

### Centro de control
- Hero editorial de bienvenida con ilustración geométrica local.
- Cuatro indicadores compactos.
- Progreso académico y siguiente objetivo con jerarquía diferenciada.
- Actividad reciente y estado local separados en paneles.
- Accesos a espacios de trabajo con tarjetas más limpias.

### Roadmap ASCENSO
- Cabecera de proyecto con ilustración de ruta.
- Resumen de métricas en una franja compacta.
- Filtros integrados en una superficie clara.
- Tarjetas de etapa con numeración, estado, metadatos y acción bien ordenados.
- Se conserva la información oficial, los estados de bloqueo y la nota MVP.

### Lección
- Navegación de contenido lateral en escritorio.
- Columna principal de lectura con ancho controlado.
- Hero ilustrado y jerarquía tipográfica para lectura prolongada.
- Bloques de teoría, ejemplos y ejercicios con superficies y separación consistentes.
- En pantallas estrechas, el índice se integra arriba del contenido.

### Gamificación
- Cabecera narrativa con ilustración.
- Resumen de monedas y rachas.
- Se conservan logros, avatar, mundo, misiones, transacciones e inventario.

## Recursos locales

- `static/images/experience/dashboard-architecture.svg`
- `static/images/experience/ascenso-path.svg`
- `static/images/experience/learning-studio.svg`

Los recursos son SVG propios, sin scripts, fuentes ni imágenes remotas. Se mantienen en el repositorio para funcionar en instalaciones offline-first.

## Validación

Se añaden pruebas de contrato para:
- carga del CSS de experiencia después de las capas anteriores;
- presencia de las nuevas composiciones en los flujos principales;
- existencia y validez XML de los SVG;
- análisis sintáctico de las plantillas Django;
- respeto por movimiento reducido y ausencia de URLs externas en la hoja nueva.

La inspección visual en navegador y la ejecución de la suite completa deben realizarse en un entorno de ejecución del proyecto. No se declara validación visual hasta realizar esa comprobación.

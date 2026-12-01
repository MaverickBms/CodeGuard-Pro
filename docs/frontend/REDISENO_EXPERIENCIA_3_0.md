# CodeGuard Pro — Rediseño de experiencia 4.0

## Objetivo

La iteración 4.0 convierte el dashboard en un centro de control de aprendizaje más compacto y orientado a la acción. La interfaz prioriza el progreso real, el siguiente objetivo y la actividad, reduce el peso del encabezado decorativo y conserva la navegación y las funcionalidades existentes.

## Dirección visual

- Producto educativo profesional: jerarquía clara, superficies discretas y controles consistentes.
- Dashboard centrado en datos: métricas resumidas, progreso visual y siguiente objetivo.
- Bienvenida compacta: identidad de marca e ilustración local sin ocupar la mayor parte de la primera pantalla.
- Sistema adaptable: composición responsive y tokens semánticos que respetan los doce temas.
- Privacidad visible sin alertas dominantes: el estado local se presenta como indicador secundario.
- Recursos locales y funcionamiento offline-first, sin CDN ni dependencias remotas.

## Pantallas intervenidas

### Centro de control — Command Center 4.0

- Cabecera compacta de identidad y estado local.
- Bienvenida editorial de menor altura con accesos directos y arte vectorial local.
- Cuatro indicadores de progreso en una franja equilibrada.
- Panel académico con anillo de progreso y barra de avance.
- Tarjeta de siguiente objetivo con acción principal.
- Actividad reciente y estado del entorno en paneles separados.
- Espacios de trabajo en tarjetas compactas y responsive.
- Navegación lateral y cabecera general con densidad más contenida.

La plantilla conserva los datos dinámicos y las rutas Django ya existentes: no sustituye métricas por valores ficticios ni elimina los estados de módulos no implementados.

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
- `static/css/dashboard-command-center.css`

Los recursos son locales y no requieren servicios externos. La nueva capa del dashboard se carga después de la identidad de los doce temas para que los componentes hereden los tokens cromáticos activos.

## Validación

Se amplían las pruebas de contrato para:
- orden de carga de las hojas CSS;
- presencia de las nuevas composiciones en los flujos principales;
- existencia y validez XML de los SVG;
- análisis sintáctico de las plantillas Django;
- diseño responsive y respeto por movimiento reducido;
- ausencia de recursos externos en la nueva hoja del dashboard.

La inspección visual en navegador/Electron y la ejecución de la suite completa deben realizarse en el entorno local. No se declara validación de runtime hasta ejecutar esas comprobaciones.

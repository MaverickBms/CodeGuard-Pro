# Identidades visuales de los doce temas

## Corrección de la causa

La hoja anterior declaraba stacks como Inter, Orbitron, Cinzel, Oswald y otras familias, pero no incluía sus archivos. En instalaciones locales que no tienen esas tipografías, el navegador sustituía las familias ausentes por fuentes genéricas; por eso varias apariencias terminaban viéndose casi iguales. Además, la capa de experiencia redefinía el fondo del body después del sistema visual anterior.

La corrección añade una última hoja, `static/css/theme-personalities.css`, que:
- carga las familias locales disponibles del repositorio (Liberation Sans y Caladea) mediante `@font-face`;
- asigna tipografías reales y tratamientos tipográficos distintos por tema, con fallback local;
- vuelve a aplicar los fondos después de la hoja de experiencia;
- define identidad propia para fondos, texturas, sidebar, cabecera, superficies, tarjetas, controles y cabeceras de página;
- mantiene los recursos offline-first, sin CDN ni fuentes remotas.

## Las doce direcciones

| Tema | Dirección |
|---|---|
| Claro | Editorial cálido, papel, tinta y serif de lectura |
| Oscuro | Estudio nocturno, superficies de tinta y malva |
| Alto contraste | Negro absoluto, amarillo de señal y bordes fuertes |
| Retro Pixel | Consola 16-bit, retícula y geometría cuadrada |
| Cyberpunk | HUD neón, diagonales y acentos cian/magenta |
| Fantasía | Códice, pergamino y serif clásica |
| Ciencia ficción | Panel orbital, retícula y cian técnico |
| Guerrero | Forja industrial, placas y bronce |
| Mago | Biblioteca arcana, lavanda y tipografía elegante |
| Pícaro | Sigilo, bosque oscuro y superficies austeras |
| Paladín | Santuario marfil y oro ceremonial |
| Mago oscuro | Grimorio gótico, tinta violeta y aura espectral |

## Tipografías

Los archivos existentes en `static/fonts/` se cargan como las familias internas `CG Sans` y `CG Serif`. Las variantes monoespaciadas usan pilas locales del sistema con alternativas comunes. No se depende de que el usuario tenga instaladas fuentes comerciales ni se solicitan tipografías a Internet.

## Validación automatizada añadida

- La nueva hoja debe cargarse después de `visual-system.css` y `experience-redesign.css`.
- Los doce selectores de tema deben existir.
- Los seis archivos tipográficos locales deben existir y estar declarados.
- El CSS debe tener bloques balanceados y no incluir recursos remotos.
- El gestor debe aplicar el atributo de tema tanto al documento como al body.
- La plantilla base debe seguir siendo analizable por Django.

La comprobación en navegador/Electron sigue siendo necesaria para validar el aspecto renderizado en cada sistema operativo.

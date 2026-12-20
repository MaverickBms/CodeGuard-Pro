# Auditoría de cobertura académica — CodeGuard Pro 1.0.0

**Fecha de inspección:** 2026-12-20  
**Rama auditada:** `main`  
**Commit de referencia:** `2cabe8203dcfcc5ef8f7b327f520dcadfcff446e`  
**Alcance:** inventario curricular JSON, lote de contenido académico 0.1 y lote de quizzes incluido en el repositorio.

## 1. Resultado ejecutivo

| Indicador | Resultado |
|---|---:|
| Etapas en ASCENSO 3.1 | 33 |
| Módulos | 212 |
| Títulos de lección | 1.946 |
| Registros de contenido académico | 8 |
| Títulos cubiertos por contenido | 8 |
| Títulos sin cuerpo en el lote auditado | 1.938 |
| Cobertura de títulos | 0,41 % |
| Ejemplos | 8 |
| Ejercicios | 16 |
| Fuentes bibliográficas registradas | 16 |
| Videos registrados | 8 |
| Lecciones del lote sin video | 0 |

Las ocho lecciones cubiertas pertenecen al módulo 0.1 de la etapa 0. El lote contiene estructura amplia (objetivos, conocimientos previos, introducción, teoría, explicación sencilla, conceptos, aplicaciones, errores, evaluación, bibliografía, ejemplos, ejercicios, fuentes y videos).

**Conclusión:** el módulo 0.1 tiene un primer lote de contenido estructurado, pero la cobertura global del roadmap es insuficiente para declarar completo el producto académico 1.0.0.

## 2. Fuentes inspeccionadas

- `apps/roadmaps/data/ascenso_3_1.json`
- `apps/roadmaps/data/contenido_academico_0_1.json`
- `apps/roadmaps/data/quizzes_ejemplo.json`
- `apps/roadmaps/management/commands/cargar_contenido_academico.py`
- `apps/roadmaps/management/commands/cargar_quizzes.py`

La comparación de claves `etapa + módulo + título` encontró coincidencia exacta para los ocho registros; no se detectaron títulos duplicados ni registros de contenido huérfanos en este lote.

## 3. Lecciones cubiertas

1. Aprendizaje activo.
2. Pensamiento crítico.
3. Método Feynman.
4. Repetición espaciada.
5. Práctica deliberada.
6. Resolución de problemas.
7. Descomposición de problemas complejos.
8. Aprendizaje basado en proyectos.

Cada una contiene al menos un ejemplo, dos ejercicios, dos fuentes y un recurso audiovisual. Esta inspección verificó la estructura y los metadatos locales; **no vuelve a certificar** la vigencia de DOI/URLs, la calidad real de los videos, sus subtítulos, derechos, ni la revisión pedagógica humana.

## 4. Evaluaciones y quizzes

El único archivo de datos de quiz encontrado en el árbol de `main` es `apps/roadmaps/data/quizzes_ejemplo.json`. Contiene un solo quiz en estado `borrador`, con dos preguntas que se identifican expresamente como ejemplos/placeholder y texto pendiente de reemplazo y trazabilidad.

No se encontró `apps/roadmaps/data/quizzes.json`, aunque `cargar_quizzes.py` usa ese nombre como ruta predeterminada. Por tanto:
- El archivo de ejemplo no es una evaluación lista para publicar.
- La carga por defecto requiere un archivo `quizzes.json` que no está en el árbol auditado.
- No debe afirmarse que hay evaluaciones publicadas basándose en este lote.
- La cantidad real publicada en una instalación existente requiere consultar su base de datos; el repositorio por sí solo no prueba el estado de cada perfil.

## 5. Riesgos y acciones

| Prioridad | Acción | Criterio de cierre |
|---|---|---|
| P0 | Crear al menos un quiz real y trazable para 0.1 | Objetivos y fuentes verificables; preguntas no placeholder; revisión; carga y publicación probadas. |
| P0 | Corregir el flujo de datos del quiz | El archivo por defecto existe o el comando documenta/valida explícitamente la ruta; prueba de instalación limpia. |
| P1 | Ampliar contenido al siguiente módulo/etapa por lotes revisables | Cada título cubierto con cuerpo completo, fuentes, ejemplos y ejercicios; importación idempotente y validación. |
| P1 | Revalidar videos y fuentes | URL accesible, correspondencia temática, idioma/subtítulos, duración y revisión pedagógica documentados. |
| P2 | Automatizar informe de cobertura | Reporte de títulos totales, cubiertos, pendientes, duplicados y huérfanos desde JSON/DB. |

## 6. Procedimiento reproducible

Desde la raíz del repositorio, en un entorno Python con dependencias instaladas:

```bash
python -m json.tool apps/roadmaps/data/ascenso_3_1.json >/dev/null
python -m json.tool apps/roadmaps/data/contenido_academico_0_1.json >/dev/null
python -m json.tool apps/roadmaps/data/quizzes_ejemplo.json >/dev/null
python manage.py cargar_ascenso --help
python manage.py cargar_contenido_academico --help
python manage.py cargar_quizzes --help
```

Para medir cobertura instalada, ejecutar la auditoría sobre una copia aislada de la base de datos y registrar commit, perfil, fecha y comandos. No ejecutar comandos de carga/publicación sobre datos de usuario reales durante una auditoría.

## 7. Limitaciones de esta auditoría

- Se inspeccionaron archivos versionados de `main`; no se accedió a la base de datos de una instalación real.
- No se verificaron enlaces externos en vivo ni se reprodujeron videos.
- La presencia de contenido en JSON no implica que esté aprobado o publicado por el flujo editorial.
- Los recuentos son válidos para el commit indicado y deben recalcularse tras cambios de roadmap o contenido.

# Plantilla editorial reutilizable de lección (CodeGuard Pro)

> Estado: **borrador editorial** (plantilla). No publica contenido automáticamente.

## Propósito

Estandarizar la creación de lecciones ASCENSO para que el contenido sea:

- pedagógicamente progresivo (explicación antes de exigir producción),
- trazable (fuentes, versión, estado editorial),
- evaluable (ejercicios/evaluación con criterios explícitos),
- compatible con la carga actual del proyecto.

## Flujo real actual (auditado)

1. **Estructura académica (ASCENSO)**: `apps/roadmaps/data/ascenso_3_1.json` define roadmap/etapas/módulos/lecciones. Se carga con `python manage.py cargar_roadmap` (`apps/roadmaps/bootstrap.py`, `apps/roadmaps/services.py`).
2. **Contenido académico de módulo (authoring JSON)**: `apps/roadmaps/data/contenido_academico_0_1.json` contiene lecciones con teoría/ejemplos/ejercicios/fuentes/videos (estructura por módulo). Su validación/cobertura se prueba en `apps/roadmaps/tests/test_academic_content.py` y scripts de verificación.
3. **Contenido versionado importable (schema v1)**: documentos JSON validados por `apps/roadmaps/content_import.py` (`schema_version=1`, snapshot con `leccion.clave` UUID, contenido, ejemplos, ejercicios, fuentes). Se importan con `python manage.py importar_contenido` / servicios de importación y crean/actualizan `VersionContenidoLeccion` (estado editorial: borrador/revisión/aprobada/publicada).
4. **Paquetes/snapshots distribuidos**: `publisher.py` / `distribution.py` / `installer.py` / `sync_client.py` gestionan paquetes de conocimiento instalados (`PaqueteConocimientoInstalado`) y sincronización (`EstadoSincronizacion`). La vista de lección muestra contenido activo desde versión/paquete (`obtener_contenido_activo`).
5. **Evaluaciones (quizzes/exámenes)**: `apps/roadmaps/data/quizzes.json` (borrador) se carga con `python manage.py cargar_quizzes` (`services_carga_evaluaciones.py`) creando `Quiz`/`Pregunta`. Estado editorial: `borrador` o `publicado`. El servicio `evaluar_quiz` solo acepta quizzes **publicados** y calcula puntuación en servidor.
6. **Visualización**: `apps/roadmaps/views.py` + plantillas `templates/roadmaps/` muestran etapa/módulo/lección, contenido activo, ejercicios (evaluador determinista) y evaluaciones publicadas.

### Desconexiones/riesgos observados

- Existen **dos formatos de contenido** (authoring de módulo 0.1 y documento importable v1). Deben mantenerse mapeados; no asumir que un JSON de authoring se importa directamente por `importar_contenido` sin adaptación.
- El contenido visible depende de `VersionContenidoLeccion` publicada/activa o paquete activo; un JSON en `data/` no se muestra automáticamente si no se importa/publica.
- Los quizzes en `data/quizzes.json` son borradores hasta revisión/publicación explícita.
- Videos/fuentes externas son complementarias; la lección debe ser útil offline.

## Plantilla editorial (campos)

### Identificación
- `etapa` (número), `modulo` (código), `leccion` (orden), `nivel` (`fundamentos|intermedio|avanzado`).
- `clave_contenido` (UUID estable) para el esquema importable v1.

### Objetivos y contexto
- `objetivos` (3-6, medibles, verbo observable).
- `conocimientos_previos` (lista concreta).
- `introduccion` (problema real + para qué sirve).

### Desarrollo conceptual (progresivo)
- `conceptos_fundamentales` (definiciones claras, una idea por bloque).
- `teoria_tecnica` (profundidad técnica precisa).
- `explicacion_sencilla` (analogía/lectura simple, sin perder corrección).
- `aplicaciones_practicas` (contextos reales).
- `errores_frecuentes` (error → por qué ocurre → cómo evitarlo).

### Práctica
- `ejemplos[]`: `titulo`, `contexto`, `lenguaje`, `codigo`, `salida_esperada`, `explicacion`, `nivel`.
- `ejercicios[]`: `titulo`, `enunciado`, `instrucciones`, `lenguaje`, `nivel`, `codigo_inicial` (opcional), `pista`, `criterio_evaluacion`/evaluador determinista.

### Evaluación
- `evaluacion_aprendizaje` (qué demuestra el estudiante).
- Quiz/examen asociado (borrador por defecto): preguntas con `objetivo`, `fuente`/trazabilidad, formato válido y respuesta correcta verificable.

### Soporte y trazabilidad
- `bibliografia_complementaria` (referencias verificables).
- `fuentes[]` (título, publicador, edición, url/localizador, licencia/nota).
- `videos[]` (solo si aportan valor directo; incluir título/canal/url; marcados como complemento opcional).

## Checklist de calidad antes de publicar

- [ ] Objetivos medibles y alineados con el contenido.
- [ ] Prerrequisitos explícitos.
- [ ] Explicación correcta técnicamente y comprensible.
- [ ] Ejemplos ejecutables/legibles y explicados.
- [ ] Ejercicios con criterio de corrección determinista o rúbrica clara.
- [ ] Evaluación coherente con objetivos (sin trampas, una respuesta correcta cuando aplique).
- [ ] Fuentes verificables y trazabilidad completa.
- [ ] Estado editorial correcto (borrador/revisión/aprobada/publicada).
- [ ] Probado en Linux; sin datos personales en fixtures.

## Mapeo a visualización actual

- `teoria_tecnica` + `explicacion_sencilla` + `conceptos_fundamentales` → paneles de contenido de `templates/roadmaps/leccion.html`.
- `ejemplos[]` → bloque "Ejemplos".
- `ejercicios[]` → bloque "Ejercicios y talleres" (evaluación determinista cuando hay evaluador).
- `evaluacion_aprendizaje` / quizzes publicados → bloque de evaluación.
- `fuentes[]` / `bibliografia_complementaria` → sección de fuentes/trazabilidad.
- `videos[]` → sección de videos complementarios (externos, opcionales).
- Estado editorial (`borrador/publicado`) se muestra en la UI; los borradores no se presentan como contenido publicado.

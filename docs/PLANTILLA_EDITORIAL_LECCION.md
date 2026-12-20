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

## Comando de adaptación/importación (implementado)

Comando: `python manage.py contenido_editorial <archivo.json> [--validar|--generar DIR|--dry-run|--importar --actor USER]`

- `--validar`: valida estructura editorial (sin escribir en BD).
- `--generar DIR`: genera documentos JSON v1 (requiere BD para resolver UUID de lecciones ASCENSO; no escribe en BD).
- `--dry-run`: compara con versiones existentes y reporta qué crearía/duplicaría y prerequisitos faltantes (sin escribir en BD).
- `--importar --actor USER`: transaccional e idempotente. Crea prerequisitos faltantes (fuentes/ejemplos/ejercicios) con UUID deterministas, luego usa el importador v1 existente para crear `VersionContenidoLeccion` en **borrador**. No publica.

Ejemplos:

```bash
python manage.py contenido_editorial apps/roadmaps/data/contenido_academico_0_1.json --validar
python manage.py contenido_editorial apps/roadmaps/data/contenido_academico_0_1.json --dry-run --settings=config.settings.development
python manage.py contenido_editorial apps/roadmaps/data/contenido_academico_0_1.json --generar /tmp/v1-docs --settings=config.settings.development
python manage.py contenido_editorial apps/roadmaps/data/contenido_academico_0_1.json --importar --actor editor --settings=config.settings.development
```

## Incompatibilidades reales (formato authoring vs v1)

- `videos[]`: no existe en snapshot v1. Se reportan explícitamente; se gestionan por `RecursoAudiovisual`/flujo editorial extendido.
- `ejercicios[].evaluador` (y `pista`/`criterio_evaluacion`): no existen en snapshot v1 de ejercicio. Se preservan en la fuente authoring JSON; el snapshot v1 conserva enunciado/instrucciones/nivel/código inicial/obligatorio/orden.
- `ejemplos[].nivel`: no existe en snapshot v1 de ejemplo; se preserva en fuente authoring.
- Fuentes authoring (publicador/url/edicion/licencia/nota) se mapean a `FuenteConocimiento` + `ReferenciaFuenteContenido` (rol=`complementaria`, uso=`original`). La clave de fuente es determinista (`uuid5` por URL+edición) salvo reutilización de una fuente ya registrada con misma URL/edición.
- UUIDs de ejemplos/ejercicios son deterministas (`uuid5` por lección+tipo+orden+titulo). No se generan aleatorios por ejecución.

## Identidad estable de recursos (iteración 5)

- `ejemplos[]` y `ejercicios[]` aceptan campo opcional `id` (texto estable definido por el autor).
- Si `id` está presente, el UUID determinista usa `id` (estable ante renombre/reorden).
- Si `id` no está presente, se usa el esquema heredado (`orden+titulo`) por compatibilidad con contenido ya importado; se emite aviso. Para nuevas revisiones editoriales, añadir `id`.
- IDs duplicados dentro de la misma lección se rechazan.

## Campos no representados en snapshot v1 (análisis)

- **Videos / RecursoAudiovisual**: existen en authoring y en modelo `RecursoAudiovisual`; no en snapshot v1. Integración segura recomendada: importar/sincronizar videos desde authoring al modelo `RecursoAudiovisual` en el mismo comando transaccional (o paso explícito) ligado a la lección, sin publicar automáticamente; no duplicar en snapshot v1 hasta ampliar esquema.
- **Evaluadores de ejercicios**: existen en authoring (`evaluador`) y en `ConfiguracionEvaluacion`/modelo de intentos; snapshot v1 no los incluye. Integración recomendada: materializar `ConfiguracionEvaluacion` por ejercicio (upsert idempotente por ejercicio) en fase de importación editorial explícita.
- **Pistas/criterio_evaluacion**: no representadas en snapshot v1; pueden mapearse a campos del ejercicio (`pista_1..3` / notas) mediante importación editorial explícita.
- **Nivel de ejemplo**: no existe en `EjemploLeccion` ni snapshot v1; requiere decisión de esquema (campo nuevo o metadata). Documentado; no implementado.

## Sincronización de videos y evaluadores (iteración 6)

- `contenido_editorial --importar` sincroniza también:
  - **Videos** (`RecursoAudiovisual`) por `(lección, video_id YouTube)`: crea como `pendiente`/no aprobado pedagógicamente; en actualizaciones preserva estado de revisión/verificación/pedagógico existente. No publica automáticamente.
  - **Evaluadores** soportados (`respuesta_exacta`, `codigo_contiene`) como `ConfiguracionEvaluacion` versión 1 por ejercicio (upsert idempotente). Evaluadores no soportados: error explícito.
- La importación sigue siendo transaccional: si falla validación/materialización, no se dejan cambios parciales.

## Idempotencia de evaluaciones (quiz)

- `ResultadoEvaluacion.idempotency_key` (opcional) con unicidad `(usuario, quiz, idempotency_key)`.
- Misma clave + mismo payload => devuelve el resultado ya registrado (sin duplicar).
- Misma clave + payload distinto => rechazo.
- Clientes sin clave: compatibilidad mantenida (guardia de doble envío idéntico reciente).

## Política de publicación (iteración 7)

- La importación editorial crea/actualiza contenido en estado **pendiente** (ejemplos/ejercicios `publicado=False`, videos `disponible=False`, revisión pendiente). Nunca aprueba ni publica automáticamente.
- Reimportar **no degrada** estados existentes ya aprobados/publicados/verificados.
- Los evaluadores se asocian por `clave_contenido` determinista (derivada del `id` editorial estable cuando existe). Si falta `id` en contenido legacy, se usa fallback inequívoco (lección+orden+título único); si hay ambigüedad la importación falla (transacción abortada).

## Idempotencia de evaluaciones (actualización)

- Con `idempotency_key` explícita: misma clave+payload => devuelve resultado existente; misma clave+payload distinto => rechazo; claves distintas => intentos independientes (la guardia de 10s no aplica).
- Sin clave (clientes legacy): se mantiene guardia de 10s por payload idéntico reciente (limitación: no distingue intención legítima en ventana corta).
- Recuperación de carrera por constraint única se hace con savepoint (transacción externa permanece válida).

"""Adaptador editorial (authoring JSON módulo) -> documentos importables v1.

No duplica reglas de negocio del importador v1: genera documentos que luego
se validan/importan con ``content_import.validar_directorio_contenido`` y
``content_import.importar_documentos_validados``.

El adaptador:
- Valida estructura del formato editorial sin escribir en BD.
- Resuelve identidad curricular contra ASCENSO (lectura) cuando se solicita.
- Genera UUID deterministas (uuid5) para fuentes/ejemplos/ejercicios.
- No inventa contenido ni descarta campos silenciosamente: los campos sin
  representación en snapshot v1 se reportan explícitamente.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path

from .models import Leccion

AUTHORING_SCHEMA_VERSION = 1
NAMESPACE = uuid.UUID("8d4f8e2b-5b2d-4b6a-9f7e-2f6c1a4d9b10")

REQUIRED_LESSON_KEYS = {
    "etapa", "modulo", "leccion", "nivel", "objetivos", "conocimientos_previos",
    "introduccion", "teoria_tecnica", "explicacion_sencilla", "conceptos_fundamentales",
    "aplicaciones_practicas", "errores_frecuentes", "evaluacion_aprendizaje",
    "bibliografia_complementaria", "ejemplos", "ejercicios", "fuentes", "videos",
}
OPTIONAL_LESSON_KEYS = {"id", "titulo", "descripcion", "tipo", "orden"}
ALLOWED_LESSON_KEYS = REQUIRED_LESSON_KEYS | OPTIONAL_LESSON_KEYS
NIVELES = {"fundamentos", "basico", "intermedio", "avanzado"}
NIVEL_MAP = {"fundamentos": "basico", "basico": "basico", "intermedio": "intermedio", "avanzado": "avanzado"}


class EditorialAdapterError(ValueError):
    pass


def _err(path: str, msg: str) -> EditorialAdapterError:
    return EditorialAdapterError(f"{path}: {msg}")


def _text(value, path, *, required=False, max_len=None):
    if not isinstance(value, str):
        raise _err(path, "debe ser texto.")
    value = value.strip()
    if required and not value:
        raise _err(path, "no puede estar vacío.")
    if max_len is not None and len(value) > max_len:
        raise _err(path, f"supera {max_len} caracteres.")
    return value


def _list_of_str(value, path):
    if not isinstance(value, list) or not value:
        raise _err(path, "debe ser una lista no vacía.")
    out = []
    for i, item in enumerate(value):
        out.append(_text(item, f"{path}[{i}]", required=True))
    return out


def _stable_uuid(*parts: str) -> str:
    return str(uuid.uuid5(NAMESPACE, ":".join(parts)))


def _reject_duplicate_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise EditorialAdapterError(f"Clave JSON duplicada: {key}")
        result[key] = value
    return result


def load_authoring_json(path: Path) -> dict:
    if path.is_symlink() or not path.is_file() or path.suffix.lower() != ".json":
        raise EditorialAdapterError(f"{path.name}: solo se admite un archivo JSON regular.")
    raw = path.read_bytes()
    if len(raw) > 2 * 1024 * 1024:
        raise EditorialAdapterError(f"{path.name}: supera el límite de 2 MiB.")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise EditorialAdapterError(f"{path.name}: no es UTF-8 válido.") from exc
    try:
        data = json.loads(text, object_pairs_hook=_reject_duplicate_pairs)
    except json.JSONDecodeError as exc:
        raise EditorialAdapterError(f"{path.name}: JSON inválido en línea {exc.lineno}, columna {exc.colno}.") from exc
    except RecursionError as exc:
        raise EditorialAdapterError(f"{path.name}: estructura JSON demasiado profunda.") from exc

    def _depth(value, level=0):
        if level > 20:
            raise EditorialAdapterError(f"{path.name}: estructura JSON demasiado profunda.")
        if isinstance(value, dict):
            for v in value.values():
                _depth(v, level + 1)
        elif isinstance(value, list):
            for v in value:
                _depth(v, level + 1)
    _depth(data)
    return data


def validate_authoring_structure(data: dict, *, source_name: str = "contenido") -> list[dict]:
    if not isinstance(data, dict):
        raise EditorialAdapterError(f"{source_name}: el documento debe ser un objeto JSON.")
    allowed_root = {"schema_version", "modulo", "lecciones"}
    missing_root = allowed_root - set(data)
    unknown_root = set(data) - allowed_root
    if missing_root:
        raise EditorialAdapterError(f"{source_name}: faltan propiedades: {', '.join(sorted(missing_root))}.")
    if unknown_root:
        raise EditorialAdapterError(f"{source_name}: propiedades no admitidas: {', '.join(sorted(unknown_root))}.")
    if type(data.get("schema_version")) is not int or data["schema_version"] != AUTHORING_SCHEMA_VERSION:
        raise EditorialAdapterError(f"{source_name}.schema_version: versión no soportada.")
    # Real format: modulo is a string like "0.1"; also accept object {etapa,numero,titulo}
    modulo_raw = data["modulo"]
    if isinstance(modulo_raw, str):
        modulo_num_header = _text(modulo_raw, f"{source_name}.modulo", required=True, max_len=20)
        modulo_etapa_header = None
    elif isinstance(modulo_raw, dict):
        for k in ("etapa", "numero", "titulo"):
            if k not in modulo_raw:
                raise _err(f"{source_name}.modulo", f"falta '{k}'.")
        modulo_num_header = _text(str(modulo_raw["numero"]), f"{source_name}.modulo.numero", required=True, max_len=20)
        if type(modulo_raw["etapa"]) is not int or modulo_raw["etapa"] < 0:
            raise _err(f"{source_name}.modulo.etapa", "debe ser entero >= 0.")
        modulo_etapa_header = modulo_raw["etapa"]
    else:
        raise _err(f"{source_name}.modulo", "debe ser texto o un objeto con etapa/numero/titulo.")

    lecciones = data["lecciones"]
    if not isinstance(lecciones, list) or not lecciones:
        raise _err(f"{source_name}.lecciones", "debe ser una lista no vacía.")

    seen = set()
    normalized = []
    for i, item in enumerate(lecciones):
        p = f"{source_name}.lecciones[{i}]"
        if not isinstance(item, dict):
            raise _err(p, "debe ser un objeto.")
        missing = REQUIRED_LESSON_KEYS - set(item)
        unknown = set(item) - ALLOWED_LESSON_KEYS
        if missing:
            raise _err(p, f"faltan propiedades: {', '.join(sorted(missing))}.")
        if unknown:
            raise _err(p, f"propiedades no admitidas: {', '.join(sorted(unknown))}.")
        if type(item["etapa"]) is not int or item["etapa"] < 0:
            raise _err(f"{p}.etapa", "debe ser entero >= 0.")
        if not isinstance(item["modulo"], (str, int)) or isinstance(item["modulo"], bool):
            raise _err(f"{p}.modulo", "debe ser texto o entero.")
        if not isinstance(item["leccion"], (str, int)) or isinstance(item["leccion"], bool):
            raise _err(f"{p}.leccion", "debe ser texto o entero.")
        modulo_num = _text(str(item["modulo"]), f"{p}.modulo", required=True, max_len=20)
        leccion_num = _text(str(item["leccion"]), f"{p}.leccion", required=True, max_len=220)
        key = (item["etapa"], modulo_num, leccion_num)
        if key in seen:
            raise _err(p, "lección duplicada en el lote.")
        seen.add(key)
        nivel = _text(str(item["nivel"]), f"{p}.nivel", required=True).lower()
        if nivel not in NIVELES:
            raise _err(f"{p}.nivel", "nivel no permitido.")
        for field in ("introduccion", "teoria_tecnica", "explicacion_sencilla",
                      "conceptos_fundamentales", "aplicaciones_practicas", "errores_frecuentes",
                      "evaluacion_aprendizaje", "bibliografia_complementaria"):
            _text(item[field], f"{p}.{field}", required=True)
        # Real format uses multiline strings; accept list or string.
        if isinstance(item["objetivos"], str):
            _text(item["objetivos"], f"{p}.objetivos", required=True)
        else:
            _list_of_str(item["objetivos"], f"{p}.objetivos")
        if isinstance(item["conocimientos_previos"], str):
            _text(item["conocimientos_previos"], f"{p}.conocimientos_previos", required=True)
        else:
            _list_of_str(item["conocimientos_previos"], f"{p}.conocimientos_previos")
        _validate_examples(item["ejemplos"], p)
        _validate_exercises(item["ejercicios"], p)
        _validate_sources(item["fuentes"], p)
        _validate_videos(item["videos"], p)
        if modulo_num != modulo_num_header:
            raise _err(p, "módulo no coincide con el encabezado del lote.")
        if modulo_etapa_header is not None and item["etapa"] != modulo_etapa_header:
            raise _err(p, "etapa no coincide con el encabezado del lote.")
        normalized.append(item)
    return normalized


def _validate_examples(examples, p):
    if not isinstance(examples, list):
        raise _err(f"{p}.ejemplos", "debe ser una lista.")
    seen_ids = set()
    for i, ex in enumerate(examples):
        ep = f"{p}.ejemplos[{i}]"
        if not isinstance(ex, dict):
            raise _err(ep, "debe ser un objeto.")
        required = {"titulo", "contexto", "lenguaje", "codigo", "salida_esperada", "explicacion"}
        optional = {"nivel", "id"}
        missing = required - set(ex)
        unknown = set(ex) - (required | optional)
        if missing:
            raise _err(ep, f"faltan propiedades: {', '.join(sorted(missing))}.")
        if unknown:
            raise _err(ep, f"propiedades no admitidas: {', '.join(sorted(unknown))}.")
        _text(ex["titulo"], f"{ep}.titulo", required=True, max_len=180)
        _text(ex["explicacion"], f"{ep}.explicacion", required=True)
        for f in ("contexto", "lenguaje", "codigo", "salida_esperada"):
            _text(ex[f], f"{ep}.{f}", required=False)
        if "nivel" in ex:
            nivel = _text(ex["nivel"], f"{ep}.nivel", required=True).lower()
            if nivel not in NIVELES:
                raise _err(f"{ep}.nivel", "nivel no permitido.")
        if "id" in ex:
            ex_id = _text(ex["id"], f"{ep}.id", required=True, max_len=120)
            if ex_id in seen_ids:
                raise _err(f"{ep}.id", "id de ejemplo duplicado en la lección.")
            seen_ids.add(ex_id)


def _validate_exercises(exercises, p):
    if not isinstance(exercises, list):
        raise _err(f"{p}.ejercicios", "debe ser una lista.")
    seen_ids = set()
    for i, ex in enumerate(exercises):
        ep = f"{p}.ejercicios[{i}]"
        if not isinstance(ex, dict):
            raise _err(ep, "debe ser un objeto.")
        # Real format: titulo,enunciado,instrucciones,nivel,obligatorio,evaluador (+ optional codigo_inicial,pista,lenguaje,criterio_evaluacion,id)
        required = {"titulo", "enunciado", "instrucciones", "nivel"}
        optional = {"obligatorio", "evaluador", "codigo_inicial", "pista", "lenguaje", "criterio_evaluacion", "id"}
        missing = required - set(ex)
        unknown = set(ex) - (required | optional)
        if missing:
            raise _err(ep, f"faltan propiedades: {', '.join(sorted(missing))}.")
        if unknown:
            raise _err(ep, f"propiedades no admitidas: {', '.join(sorted(unknown))}.")
        _text(ex["titulo"], f"{ep}.titulo", required=True, max_len=180)
        _text(ex["enunciado"], f"{ep}.enunciado", required=True)
        _text(ex["instrucciones"], f"{ep}.instrucciones", required=True)
        nivel = _text(ex["nivel"], f"{ep}.nivel", required=True).lower()
        if nivel not in NIVELES:
            raise _err(f"{ep}.nivel", "nivel no permitido.")
        if "obligatorio" in ex and not isinstance(ex["obligatorio"], bool):
            raise _err(f"{ep}.obligatorio", "debe ser booleano.")
        if "evaluador" in ex:
            evaluador = ex["evaluador"]
            if not isinstance(evaluador, dict):
                raise _err(f"{ep}.evaluador", "debe ser un objeto.")
            allowed_evaluator_keys = {"tipo", "configuracion", "permite_completar_leccion"}
            unknown_evaluator_keys = set(evaluador) - allowed_evaluator_keys
            missing_evaluator_keys = {"tipo", "configuracion"} - set(evaluador)
            if missing_evaluator_keys:
                raise _err(f"{ep}.evaluador", f"faltan propiedades: {', '.join(sorted(missing_evaluator_keys))}.")
            if unknown_evaluator_keys:
                raise _err(f"{ep}.evaluador", f"propiedades no admitidas: {', '.join(sorted(unknown_evaluator_keys))}.")
            tipo_evaluador = evaluador["tipo"]
            if not isinstance(tipo_evaluador, str) or tipo_evaluador not in {"respuesta_exacta", "codigo_contiene"}:
                raise _err(f"{ep}.evaluador.tipo", "tipo de evaluador no soportado.")
            config = evaluador["configuracion"]
            if not isinstance(config, dict):
                raise _err(f"{ep}.evaluador.configuracion", "debe ser un objeto.")
            if "permite_completar_leccion" in evaluador and type(evaluador["permite_completar_leccion"]) is not bool:
                raise _err(f"{ep}.evaluador.permite_completar_leccion", "debe ser booleano.")
            if tipo_evaluador == "respuesta_exacta":
                required_config = {"respuesta_esperada"}
                optional_config = {"sensible_mayusculas", "normalizar_espacios"}
                if required_config - set(config) or set(config) - required_config - optional_config:
                    raise _err(f"{ep}.evaluador.configuracion", "configuración no válida para respuesta_exacta.")
                _text(config["respuesta_esperada"], f"{ep}.evaluador.configuracion.respuesta_esperada", required=True, max_len=2000)
                for flag in optional_config & set(config):
                    if type(config[flag]) is not bool:
                        raise _err(f"{ep}.evaluador.configuracion.{flag}", "debe ser booleano.")
            else:
                required_config = {"fragmentos_requeridos"}
                optional_config = {"fragmentos_prohibidos"}
                if required_config - set(config) or set(config) - required_config - optional_config:
                    raise _err(f"{ep}.evaluador.configuracion", "configuración no válida para codigo_contiene.")
                for field in required_config | (optional_config & set(config)):
                    values = config[field]
                    if not isinstance(values, list):
                        raise _err(f"{ep}.evaluador.configuracion.{field}", "debe ser una lista.")
                    for j, value in enumerate(values):
                        _text(value, f"{ep}.evaluador.configuracion.{field}[{j}]", required=True, max_len=500)
                if not config["fragmentos_requeridos"]:
                    raise _err(f"{ep}.evaluador.configuracion.fragmentos_requeridos", "debe contener al menos un fragmento.")
        for f in ("lenguaje", "codigo_inicial", "pista", "criterio_evaluacion"):
            if f in ex:
                _text(ex[f], f"{ep}.{f}")
        if "id" in ex:
            ex_id = _text(ex["id"], f"{ep}.id", required=True, max_len=120)
            if ex_id in seen_ids:
                raise _err(f"{ep}.id", "id de ejercicio duplicado en la lección.")
            seen_ids.add(ex_id)


def _validate_sources(sources, p):
    if not isinstance(sources, list) or not sources:
        raise _err(f"{p}.fuentes", "debe ser una lista no vacía.")
    seen = set()
    for i, src in enumerate(sources):
        sp = f"{p}.fuentes[{i}]"
        if not isinstance(src, dict):
            raise _err(sp, "debe ser un objeto.")
        # Real format: publicador,titulo,url,edicion,licencia,evidencia,nota,localizador
        # Template format: titulo,url,tipo,licencia,por_que_se_uso
        common_required = {"titulo", "url", "licencia"}
        optional = {"publicador", "edicion", "evidencia", "nota", "localizador", "tipo", "por_que_se_uso"}
        missing = common_required - set(src)
        unknown = set(src) - (common_required | optional)
        if missing:
            raise _err(sp, f"faltan propiedades: {', '.join(sorted(missing))}.")
        if unknown:
            raise _err(sp, f"propiedades no admitidas: {', '.join(sorted(unknown))}.")
        _text(src["titulo"], f"{sp}.titulo", required=True, max_len=240)
        url = _text(src["url"], f"{sp}.url", required=True, max_len=1000)
        if not (url.startswith("https://") or url.startswith("http://")):
            raise _err(f"{sp}.url", "debe ser una URL absoluta.")
        _text(src["licencia"], f"{sp}.licencia", required=True)
        for f in optional:
            if f in src and src[f] is not None:
                if not isinstance(src[f], (str, int)):
                    raise _err(f"{sp}.{f}", "debe ser texto.")
                _text(str(src[f]) if isinstance(src[f], int) and not isinstance(src[f], bool) else src[f], f"{sp}.{f}")
        key = (url, _text(str(src.get("edicion", "")), f"{sp}.edicion"))
        if key in seen:
            raise _err(sp, "fuente duplicada en la lección (misma URL/edición).")
        seen.add(key)


def _validate_videos(videos, p):
    if not isinstance(videos, list):
        raise _err(f"{p}.videos", "debe ser una lista.")
    seen = set()
    for i, v in enumerate(videos):
        vp = f"{p}.videos[{i}]"
        if not isinstance(v, dict):
            raise _err(vp, "debe ser un objeto.")
        required = {"titulo", "canal", "url"}
        # real format has objetivo,duracion_segundos,subtitulos,descripcion,notas_verificacion
        optional = {"objetivo", "duracion_segundos", "subtitulos", "descripcion", "notas_verificacion",
                    "idioma", "resumen", "por_que_se_recomienda", "nivel"}
        missing = required - set(v)
        unknown = set(v) - (required | optional)
        if missing:
            raise _err(vp, f"faltan propiedades: {', '.join(sorted(missing))}.")
        if unknown:
            raise _err(vp, f"propiedades no admitidas: {', '.join(sorted(unknown))}.")
        _text(v["titulo"], f"{vp}.titulo", required=True)
        _text(v["canal"], f"{vp}.canal", required=True)
        url = _text(v["url"], f"{vp}.url", required=True)
        if not url.startswith("https://"):
            raise _err(f"{vp}.url", "debe usar HTTPS.")
        if url in seen:
            raise _err(vp, "video duplicado (misma URL).")
        seen.add(url)


def resolve_lesson(item: dict, *, source_name: str, index: int) -> Leccion:
    p = f"{source_name}.lecciones[{index}]"
    etapa = item["etapa"]
    modulo = str(item["modulo"])
    leccion_orden = str(item["leccion"]).strip()
    qs = Leccion.objects.select_related("modulo__etapa__roadmap").filter(
        modulo__etapa__numero=etapa,
        modulo__numero=modulo,
    )
    try:
        orden_int = int(leccion_orden)
        qs = qs.filter(orden=orden_int)
    except ValueError:
        qs = qs.filter(titulo__iexact=leccion_orden)
    matches = list(qs[:2])
    if not matches:
        raise EditorialAdapterError(f"{p}: no existe una lección ASCENSO para etapa={etapa} modulo={modulo} leccion={leccion_orden}.")
    if len(matches) > 1:
        raise EditorialAdapterError(f"{p}: referencia ambigua; hay más de una lección para etapa={etapa} modulo={modulo} leccion={leccion_orden}.")
    return matches[0]


def _build_notas(item: dict) -> str:
    parts = []
    biblio = _text(str(item.get("bibliografia_complementaria", "")), "bibliografia_complementaria")
    if biblio:
        parts.append("Bibliografía complementaria:\n" + biblio)
    videos = item.get("videos") or []
    if videos:
        lines = ["Videos recomendados (complemento externo, no embebido en snapshot v1):"]
        for v in videos:
            lines.append(f"- {v['titulo']} ({v.get('canal','')}) : {v['url']}")
        parts.append("\n".join(lines))
    return "\n\n".join(parts).strip()


def build_v1_document(item: dict, lesson: Leccion, *, source_name: str, index: int) -> tuple[dict, list[str]]:
    """Retorna (documento_v1, advertencias). No escribe en BD."""
    p = f"{source_name}.lecciones[{index}]"
    warnings: list[str] = []
    lesson_uuid = str(lesson.clave_contenido)

    fuentes_refs = []
    for src in item["fuentes"]:
        url = src["url"].strip()
        edicion = str(src.get("edicion", "") or "").strip()
        source_uuid = _stable_uuid("source", url, edicion)
        nota = src.get("nota") or src.get("por_que_se_uso") or ""
        publicador = src.get("publicador") or src.get("tipo") or "Fuente"
        localizador = src.get("localizador") or url
        fuentes_refs.append({
            "clave": source_uuid,
            "rol": "complementaria",
            "localizador": str(localizador)[:500],
            "nota_atribucion": f"{publicador}: {src['titulo']} | licencia: {src.get('licencia','')} | {nota}".strip()[:500],
            "uso_declarado": "original",
        })

    ejemplos = []
    for i, ex in enumerate(item["ejemplos"], start=1):
        explicit_id = ex.get("id")
        if explicit_id:
            clave = _stable_uuid(lesson_uuid, "ejemplo", "id", str(explicit_id).strip())
        else:
            # Compatibilidad: esquema heredado (orden+titulo). No cambiar para contenido existente.
            clave = _stable_uuid(lesson_uuid, "ejemplo", str(i), ex["titulo"].strip())
            warnings.append(f"{p}.ejemplos[{i-1}]: sin id explícito; la identidad UUID depende de orden+titulo (añade 'id' para estabilidad ante renombres/reorden)." )
        ejemplos.append({
            "clave": clave,
            "titulo": ex["titulo"].strip(),
            "contexto": ex.get("contexto", "").strip(),
            "lenguaje": ex.get("lenguaje", "").strip(),
            "codigo": ex.get("codigo", ""),
            "salida_esperada": ex.get("salida_esperada", ""),
            "explicacion": ex.get("explicacion", "").strip(),
            "orden": i - 1,
        })
        if ex.get("nivel"):
            warnings.append(f"{p}.ejemplos[{i-1}].nivel: preservado en fuente editorial; snapshot v1 de ejemplo no tiene campo nivel.")

    ejercicios = []
    for i, ex in enumerate(item["ejercicios"], start=1):
        explicit_id = ex.get("id")
        if explicit_id:
            clave = _stable_uuid(lesson_uuid, "ejercicio", "id", str(explicit_id).strip())
        else:
            # Compatibilidad: esquema heredado (orden+titulo). No cambiar para contenido existente.
            clave = _stable_uuid(lesson_uuid, "ejercicio", str(i), ex["titulo"].strip())
            warnings.append(f"{p}.ejercicios[{i-1}]: sin id explícito; la identidad UUID depende de orden+titulo (añade 'id' para estabilidad ante renombres/reorden)." )
        ejercicios.append({
            "clave": clave,
            "titulo": ex["titulo"].strip(),
            "enunciado": ex["enunciado"].strip(),
            "instrucciones": ex.get("instrucciones", "").strip(),
            "lenguaje": ex.get("lenguaje", "").strip(),
            "nivel": NIVEL_MAP.get(ex["nivel"].strip().lower(), "basico"),
            "codigo_inicial": ex.get("codigo_inicial", "") or "",
            "obligatorio": bool(ex.get("obligatorio", True)),
            "orden": i - 1,
        })
        extra = [k for k in ("pista", "criterio_evaluacion", "evaluador") if ex.get(k)]
        if extra:
            warnings.append(f"{p}.ejercicios[{i-1}]: campos {extra} no tienen representación directa en snapshot v1 de ejercicio; se preservan en la fuente editorial y en el flujo editorial extendido.")

    objetivos = item["objetivos"] if isinstance(item["objetivos"], str) else "\n".join(f"- {o}" for o in item["objetivos"])
    previos = item["conocimientos_previos"] if isinstance(item["conocimientos_previos"], str) else "\n".join(f"- {x}" for x in item["conocimientos_previos"])
    contenido = {
        "objetivos_aprendizaje": objetivos.strip(),
        "teoria_tecnica": item["teoria_tecnica"].strip(),
        "explicacion_sencilla": item["explicacion_sencilla"].strip(),
        "notas": _build_notas(item),
        "conocimientos_previos": previos.strip(),
        "introduccion": item["introduccion"].strip(),
        "conceptos_fundamentales": item["conceptos_fundamentales"].strip(),
        "aplicaciones_practicas": item["aplicaciones_practicas"].strip(),
        "errores_frecuentes": item["errores_frecuentes"].strip(),
        "evaluacion_aprendizaje": item["evaluacion_aprendizaje"].strip(),
        "bibliografia_complementaria": item["bibliografia_complementaria"].strip(),
        "nivel_dificultad": NIVEL_MAP.get(item["nivel"].strip().lower(), "basico"),
    }

    if item.get("videos"):
        warnings.append(f"{p}.videos: {len(item['videos'])} video(s) no tienen representación en snapshot v1; se gestionan por RecursoAudiovisual/flujo editorial extendido.")

    doc = {
        "schema_version": 1,
        "resumen_cambios": f"Importación editorial adaptada desde {source_name} para lección {lesson_uuid}.",
        "snapshot": {
            "esquema_version": 2,
            "leccion": {
                "clave": lesson_uuid,
                "titulo": lesson.titulo,
                "descripcion": lesson.descripcion,
                "tipo": lesson.tipo,
            },
            "contenido": contenido,
            "ejemplos": ejemplos,
            "ejercicios": ejercicios,
        },
        "fuentes": fuentes_refs,
    }
    return doc, warnings


def plan_authoring_import(data: dict, *, source_name: str) -> dict:
    """Valida estructura + resuelve contra BD (lectura) + genera documentos v1."""
    items = validate_authoring_structure(data, source_name=source_name)
    planned = []
    warnings = []
    errors = []
    seen_lesson_uuids = set()
    seen_resource_uuids = set()
    for i, item in enumerate(items):
        p = f"{source_name}.lecciones[{i}]"
        try:
            lesson = resolve_lesson(item, source_name=source_name, index=i)
        except EditorialAdapterError as exc:
            errors.append(str(exc))
            continue
        if lesson.clave_contenido in seen_lesson_uuids:
            errors.append(f"{p}: la lección ASCENSO {lesson.clave_contenido} ya fue asignada por otra entrada del lote.")
            continue
        seen_lesson_uuids.add(lesson.clave_contenido)
        try:
            doc, doc_warnings = build_v1_document(item, lesson, source_name=source_name, index=i)
        except EditorialAdapterError as exc:
            errors.append(str(exc))
            continue
        for ex in doc["snapshot"]["ejemplos"] + doc["snapshot"]["ejercicios"]:
            rid = ex["clave"]
            if rid in seen_resource_uuids:
                errors.append(f"{p}: UUID determinista de recurso colisiona: {rid}.")
            seen_resource_uuids.add(rid)
        planned.append({
            "index": i,
            "lesson": lesson,
            "document": doc,
            "filename": f"{lesson.modulo.etapa.numero:02d}-{lesson.modulo.numero}-{lesson.orden:02d}-{lesson.clave_contenido}.json",
            "warnings": doc_warnings,
            "source_originals": item.get("fuentes", []),
            "original": item,
        })
        warnings.extend(doc_warnings)
    return {
        "source_name": source_name,
        "total": len(items),
        "planned": planned,
        "errors": errors,
        "warnings": warnings,
    }

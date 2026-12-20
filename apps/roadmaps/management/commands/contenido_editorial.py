"""Valida/adapta/importa contenido editorial (authoring JSON) al flujo v1.

No publica contenido. No crea un sistema paralelo: genera documentos v1 y usa
el importador existente para crear VersionContenidoLeccion en borrador.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.roadmaps.content_import import (
    _same_provenance,
    importar_documentos_validados,
    validar_directorio_contenido,
)
from apps.roadmaps.editorial_adapter import (
    EditorialAdapterError,
    load_authoring_json,
    plan_authoring_import,
    validate_authoring_structure,
)
from apps.roadmaps.models import ConfiguracionEvaluacion, EjemploLeccion, EjercicioLeccion, FuenteConocimiento, RecursoAudiovisual, VersionContenidoLeccion


class Command(BaseCommand):
    help = "Valida, adapta o importa contenido editorial authoring JSON al importador v1 (sin publicar)."

    def add_arguments(self, parser):
        parser.add_argument("archivo", help="Ruta al JSON editorial (authoring).")
        parser.add_argument("--validar", action="store_true", help="Solo valida estructura editorial (sin BD).")
        parser.add_argument("--generar", metavar="DIR", help="Genera documentos v1 en DIR (sin escribir en BD).")
        parser.add_argument("--dry-run", action="store_true", help="Muestra qué crearía/actualizaría/rechazaría sin escribir en BD.")
        parser.add_argument("--importar", action="store_true", help="Importa como borrador (transaccional, idempotente, sin publicar).")
        parser.add_argument("--actor", help="Username del editor (is_staff) para --importar.")

    def handle(self, *args, **opts):
        path = Path(opts["archivo"]).expanduser()
        try:
            data = load_authoring_json(path)
        except EditorialAdapterError as exc:
            raise CommandError(str(exc)) from exc

        mode_flags = [bool(opts["validar"]), bool(opts["generar"]), bool(opts["dry_run"]), bool(opts["importar"])]
        if sum(mode_flags) != 1:
            raise CommandError("Elige exactamente una acción: --validar, --generar DIR, --dry-run o --importar.")

        if opts["validar"]:
            try:
                items = validate_authoring_structure(data, source_name=path.name)
            except EditorialAdapterError as exc:
                raise CommandError(str(exc)) from exc
            self.stdout.write(self.style.SUCCESS(f"Validación editorial OK: {len(items)} lección(es) en {path.name}."))
            self.stdout.write(self.style.WARNING(
                "AVISO: videos/pista/criterio_evaluacion por ejercicio/nivel de ejemplo no tienen representación directa en snapshot v1; "
                "el adaptador los reporta explícitamente y preserva la fuente authoring JSON."
            ))
            return

        try:
            plan = plan_authoring_import(data, source_name=path.name)
        except EditorialAdapterError as exc:
            raise CommandError(str(exc)) from exc

        for w in plan["warnings"]:
            self.stdout.write(self.style.WARNING(f"AVISO: {w}"))
        if plan["errors"]:
            for e in plan["errors"]:
                self.stdout.write(self.style.ERROR(f"ERROR: {e}"))
            raise CommandError(f"Adaptación fallida: {len(plan['errors'])} error(es).")

        if opts["generar"]:
            out = Path(opts["generar"]).expanduser().resolve()
            out.mkdir(parents=True, exist_ok=True)
            for item in plan["planned"]:
                target = out / item["filename"]
                target.write_text(json.dumps(item["document"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                self.stdout.write(f"GENERADO: {target}")
            self.stdout.write(self.style.SUCCESS(f"Generados {len(plan['planned'])} documento(s) v1 en {out}."))
            return

        if opts["dry_run"]:
            self._dry_run(plan)
            return

        self._import(plan, opts.get("actor"))

    def _dry_run(self, plan):
        would_create = 0
        would_skip = 0
        missing_prereqs = 0
        for item in plan["planned"]:
            doc = item["document"]
            lesson = item["lesson"]
            canonical = json.dumps(doc["snapshot"], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            candidates = VersionContenidoLeccion.objects.filter(leccion=lesson, sha256=digest)
            duplicate = any(_same_provenance(v, {"document": doc}) for v in candidates)
            status = "DUPLICADO (sin cambios)" if duplicate else "CREARÍA versión borrador"
            if duplicate:
                would_skip += 1
            else:
                would_create += 1
            for src_ref, src_orig in zip(doc["fuentes"], item.get("source_originals", [])):
                exists = (
                    FuenteConocimiento.objects.filter(clave=src_ref["clave"]).exists()
                    or FuenteConocimiento.objects.filter(url_canonica=src_orig["url"].strip(), edicion="").exists()
                )
                if not exists:
                    missing_prereqs += 1
            for ex in doc["snapshot"]["ejemplos"]:
                if not EjemploLeccion.objects.filter(clave_contenido=ex["clave"]).exists():
                    missing_prereqs += 1
            for ex in doc["snapshot"]["ejercicios"]:
                if not EjercicioLeccion.objects.filter(clave_contenido=ex["clave"]).exists():
                    missing_prereqs += 1
            self.stdout.write(f"{status}: {item['filename']} (lección {lesson.clave_contenido})")
        self.stdout.write(self.style.SUCCESS(
            f"Dry-run: {would_create} crearían versión, {would_skip} duplicados, "
            f"{missing_prereqs} prerequisito(s) de BD faltantes (se crearían en importación). Sin escrituras."
        ))

    def _import(self, plan, actor_username):
        if not actor_username:
            raise CommandError("--actor es obligatorio para --importar.")
        User = get_user_model()
        try:
            actor = User.objects.get(username=actor_username)
        except User.DoesNotExist as exc:
            raise CommandError(f"Usuario actor no existe: {actor_username}") from exc
        if not actor.is_staff or not actor.is_active:
            raise CommandError("El actor debe ser un usuario activo con is_staff.")

        with transaction.atomic():
            self._ensure_db_prereqs(plan)
            videos_stats = self._sync_videos(plan)
            evaluadores_stats = self._sync_evaluadores(plan)
            with tempfile.TemporaryDirectory() as tmp:
                tmp_path = Path(tmp)
                for item in plan["planned"]:
                    (tmp_path / item["filename"]).write_text(
                        json.dumps(item["document"], ensure_ascii=False, indent=2),
                        encoding="utf-8",
                    )
                report = validar_directorio_contenido(tmp_path)
                if report["errors"]:
                    for e in report["errors"]:
                        self.stdout.write(self.style.ERROR(f"ERROR: {e}"))
                    raise CommandError("La validación v1 del lote adaptado falló; no se importó nada.")
                result = importar_documentos_validados(report, actor=actor)

        self.stdout.write(self.style.SUCCESS(
            f"Importación editorial completada: {len(result['created'])} versión(es) borrador creadas, "
            f"{len(result['duplicates'])} duplicada(s). "
            f"Videos: {videos_stats['created']} creados, {videos_stats['updated']} actualizados. "
            f"Evaluadores: {evaluadores_stats['created']} creados, {evaluadores_stats['updated']} actualizados. "
            f"Sin publicación."
        ))

    def _ensure_db_prereqs(self, plan):
        """Crea/asegura fuentes y recursos con UUID deterministas. Idempotente."""
        for item in plan["planned"]:
            lesson = item["lesson"]
            doc = item["document"]
            originals = item.get("source_originals", [])
            for src_ref, src_orig in zip(doc["fuentes"], originals):
                url = src_orig["url"].strip()
                existing_by_key = FuenteConocimiento.objects.filter(clave=src_ref["clave"]).first()
                existing_by_url = FuenteConocimiento.objects.filter(url_canonica=url, edicion="").first()
                if existing_by_key:
                    if existing_by_key.url_canonica != url:
                        raise CommandError(
                            f"Conflicto de fuente {src_ref['clave']}: URL existente no coincide con la fuente editorial."
                        )
                    continue
                if existing_by_url:
                    # Reusar clave existente para que la referencia v1 apunte a la fuente real.
                    src_ref["clave"] = str(existing_by_url.clave)
                    continue
                FuenteConocimiento.objects.create(
                    clave=src_ref["clave"],
                    publicador=(src_orig.get("tipo") or "Fuente editorial").strip().capitalize(),
                    titulo=src_orig["titulo"].strip(),
                    url_canonica=url,
                    edicion="",
                    identificador_licencia=src_orig.get("licencia", "")[:120],
                    estado_revision_licencia="pendiente",
                    activa=True,
                    notas=f"Registrada por adaptador editorial. Uso: {src_orig.get('por_que_se_uso', '')}"[:500],
                )
            for ex in doc["snapshot"]["ejemplos"]:
                obj = EjemploLeccion.objects.filter(clave_contenido=ex["clave"]).first()
                if obj:
                    if obj.leccion_id != lesson.id:
                        raise CommandError(f"Conflicto: ejemplo {ex['clave']} pertenece a otra lección.")
                    continue
                EjemploLeccion.objects.create(
                    clave_contenido=ex["clave"], leccion=lesson, titulo=ex["titulo"],
                    contexto=ex["contexto"], lenguaje=ex["lenguaje"], codigo=ex["codigo"],
                    salida_esperada=ex["salida_esperada"], explicacion=ex["explicacion"],
                    orden=ex["orden"], publicado=False,
                )
            for ex in doc["snapshot"]["ejercicios"]:
                obj = EjercicioLeccion.objects.filter(clave_contenido=ex["clave"]).first()
                if obj:
                    if obj.leccion_id != lesson.id:
                        raise CommandError(f"Conflicto: ejercicio {ex['clave']} pertenece a otra lección.")
                    continue
                EjercicioLeccion.objects.create(
                    clave_contenido=ex["clave"], leccion=lesson, titulo=ex["titulo"],
                    enunciado=ex["enunciado"], instrucciones=ex["instrucciones"],
                    lenguaje=ex["lenguaje"], nivel=ex["nivel"],
                    codigo_inicial=ex["codigo_inicial"], obligatorio=ex["obligatorio"],
                    orden=ex["orden"], publicado=False,
                )

    def _sync_videos(self, plan):
        stats = {"created": 0, "updated": 0}
        for item in plan["planned"]:
            lesson = item["lesson"]
            for orden, video in enumerate(item.get("original", {}).get("videos", []), start=1):
                url = (video.get("url") or "").strip()
                if not url:
                    continue
                try:
                    video_id = RecursoAudiovisual.extraer_video_id(url)
                except Exception as exc:
                    raise CommandError(f"Video inválido en lección {lesson.clave_contenido}: {exc}") from exc
                defaults_new = {
                    "titulo": (video.get("titulo") or "").strip(),
                    "canal": (video.get("canal") or "").strip(),
                    "url": url,
                    "idioma": "es",
                    "subtitulos": (video.get("subtitulos") or "desconocido").strip(),
                    "duracion_segundos": video.get("duracion_segundos"),
                    "objetivo_aprendizaje": (video.get("objetivo") or "").strip(),
                    "descripcion": (video.get("descripcion") or "").strip(),
                    "estado_revision": "pendiente",
                    "estado_pedagogico": "pendiente",
                    "disponible": False,
                    "notas_verificacion": (video.get("notas_verificacion") or "").strip(),
                    "orden": orden,
                }
                obj = RecursoAudiovisual.objects.filter(leccion=lesson, video_id=video_id).first()
                if obj:
                    # Actualizar solo campos editoriales/importables; preservar revisión/verificación.
                    for field in ("titulo", "canal", "url", "idioma", "subtitulos", "duracion_segundos",
                                  "objetivo_aprendizaje", "descripcion", "orden"):
                        setattr(obj, field, defaults_new[field])
                    obj.save()
                    stats["updated"] += 1
                else:
                    RecursoAudiovisual.objects.create(leccion=lesson, video_id=video_id, **defaults_new)
                    stats["created"] += 1
        return stats

    def _resolve_ejercicio_for_sync(self, lesson, snapshot_ex, original_ex):
        """Resuelve ejercicio por clave_contenido determinista (estable). 

        Fallback legacy solo si la clave no existe: (lección, orden, título) debe
        ser único. Si no es resoluble de forma inequívoca, falla.
        """
        clave = snapshot_ex["clave"]
        obj = EjercicioLeccion.objects.filter(clave_contenido=clave).first()
        if obj:
            if obj.leccion_id != lesson.id:
                raise CommandError(
                    f"Conflicto: ejercicio {clave} pertenece a otra lección."
                )
            return obj
        # Legacy fallback (contenido previo sin clave determinista conocida en DB)
        titulo = (original_ex.get("titulo") or "").strip()
        orden = snapshot_ex.get("orden", 0)
        qs = EjercicioLeccion.objects.filter(leccion=lesson, titulo=titulo, orden=orden)
        count = qs.count()
        if count == 1:
            return qs.first()
        if count > 1:
            raise CommandError(
                f"Asociación ambigua de evaluador para ejercicio '{titulo}' (lección {lesson.clave_contenido}, orden {orden}): "
                f"{count} coincidencias legacy. Usa 'id' editorial estable."
            )
        raise CommandError(
            f"No se pudo resolver ejercicio para evaluador '{titulo}' (lección {lesson.clave_contenido}, clave {clave}). "
            f"La importación se aborta para evitar asociación incorrecta."
        )

    def _sync_evaluadores(self, plan):
        stats = {"created": 0, "updated": 0}
        supported = {"respuesta_exacta", "codigo_contiene"}
        for item in plan["planned"]:
            lesson = item["lesson"]
            ejercicios_orig = item.get("original", {}).get("ejercicios", [])
            ejercicios_snapshot = item["document"]["snapshot"]["ejercicios"]
            if len(ejercicios_orig) != len(ejercicios_snapshot):
                raise CommandError(
                    f"Inconsistencia interna: ejercicios originales/snapshot no alineados para lección {lesson.clave_contenido}."
                )
            for ex_orig, ex_snap in zip(ejercicios_orig, ejercicios_snapshot):
                evaluador = ex_orig.get("evaluador")
                if not evaluador:
                    continue
                if not isinstance(evaluador, dict):
                    raise CommandError(f"Evaluador inválido en ejercicio '{ex_orig.get('titulo')}'.")
                tipo = evaluador.get("tipo")
                if not isinstance(tipo, str) or tipo not in supported:
                    raise CommandError(
                        f"Evaluador no soportado '{tipo}' en ejercicio '{ex_orig.get('titulo')}'. "
                        f"Tipos soportados: {sorted(supported)}."
                    )
                config = evaluador.get("configuracion")
                if not isinstance(config, dict):
                    raise CommandError(f"Configuración de evaluador inválida en '{ex_orig.get('titulo')}'.")
                permite_raw = evaluador.get("permite_completar_leccion", True)
                if type(permite_raw) is not bool:
                    raise CommandError(
                        f"'permite_completar_leccion' debe ser booleano en ejercicio '{ex_orig.get('titulo')}'."
                    )
                if tipo == "respuesta_exacta":
                    required = {"respuesta_esperada"}
                    optional = {"sensible_mayusculas", "normalizar_espacios"}
                    if required - set(config) or set(config) - required - optional:
                        raise CommandError(f"Configuración de respuesta_exacta inválida en '{ex_orig.get('titulo')}'.")
                    if not isinstance(config.get("respuesta_esperada"), str) or not config["respuesta_esperada"].strip():
                        raise CommandError(f"'respuesta_esperada' inválida en '{ex_orig.get('titulo')}'.")
                    if any(type(config[key]) is not bool for key in optional if key in config):
                        raise CommandError(f"Las opciones de respuesta_exacta deben ser booleanas en '{ex_orig.get('titulo')}'.")
                elif tipo == "codigo_contiene":
                    required = {"fragmentos_requeridos"}
                    optional = {"fragmentos_prohibidos"}
                    if required - set(config) or set(config) - required - optional:
                        raise CommandError(f"Configuración de codigo_contiene inválida en '{ex_orig.get('titulo')}'.")
                    if not isinstance(config.get("fragmentos_requeridos"), list) or not config["fragmentos_requeridos"]:
                        raise CommandError(f"'fragmentos_requeridos' inválidos en '{ex_orig.get('titulo')}'.")
                    for key in required | (optional & set(config)):
                        if not isinstance(config[key], list) or any(
                            not isinstance(value, str) or not value.strip() for value in config[key]
                        ):
                            raise CommandError(f"'{key}' inválido en '{ex_orig.get('titulo')}'.")
                ejercicio = self._resolve_ejercicio_for_sync(lesson, ex_snap, ex_orig)
                permite = permite_raw
                obj = ConfiguracionEvaluacion.objects.filter(ejercicio=ejercicio, version=1).first()
                if obj:
                    obj.tipo = tipo
                    obj.configuracion = config
                    obj.activo = True
                    obj.permite_completar_leccion = permite
                    obj.save()
                    stats["updated"] += 1
                else:
                    ConfiguracionEvaluacion.objects.create(
                        ejercicio=ejercicio, version=1, tipo=tipo,
                        configuracion=config, activo=True,
                        permite_completar_leccion=permite,
                    )
                    stats["created"] += 1
        return stats


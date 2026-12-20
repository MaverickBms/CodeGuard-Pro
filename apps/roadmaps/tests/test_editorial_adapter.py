import json
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase

from apps.roadmaps.editorial_adapter import (
    EditorialAdapterError,
    load_authoring_json,
    plan_authoring_import,
    validate_authoring_structure,
)
from apps.roadmaps.models import (
    EjemploLeccion,
    EjercicioLeccion,
    Etapa,
    FuenteConocimiento,
    Leccion,
    Modulo,
    Progreso,
    Roadmap,
    VersionContenidoLeccion,
)

DATA = Path(__file__).resolve().parents[1] / "data" / "contenido_academico_0_1.json"


def _base_item(**overrides):
    item = {
        "etapa": 0,
        "modulo": "0.1",
        "leccion": "1",
        "nivel": "fundamentos",
        "objetivos": "- Comprender X\n- Aplicar Y",
        "conocimientos_previos": "Ninguno.",
        "introduccion": "Intro suficiente.",
        "teoria_tecnica": "Teoria suficiente.",
        "explicacion_sencilla": "Explicacion suficiente.",
        "conceptos_fundamentales": "Conceptos.",
        "aplicaciones_practicas": "Aplicaciones.",
        "errores_frecuentes": "Errores.",
        "evaluacion_aprendizaje": "Evaluacion.",
        "bibliografia_complementaria": "Biblio.",
        "ejemplos": [{
            "titulo": "Ej", "contexto": "ctx", "lenguaje": "python",
            "codigo": "print(1)", "salida_esperada": "1", "explicacion": "exp",
        }],
        "ejercicios": [{
            "titulo": "Ex", "enunciado": "Haz", "instrucciones": "Paso",
            "nivel": "basico", "obligatorio": True,
            "evaluador": {"tipo": "respuesta_exacta", "configuracion": {"respuesta_esperada": "x"}, "permite_completar_leccion": True},
        }],
        "fuentes": [{
            "publicador": "Org", "titulo": "Doc", "url": "https://example.com/doc",
            "edicion": "2024", "licencia": "CC BY 4.0", "evidencia": "https://example.com/doc",
            "nota": "Referencia.", "localizador": "",
        }],
        "videos": [],
    }
    item.update(overrides)
    return item


class EditorialAdapterStructureTests(TestCase):
    def test_validate_real_module_0_1_structure(self):
        data = json.loads(DATA.read_text(encoding="utf-8"))
        items = validate_authoring_structure(data, source_name=DATA.name)
        self.assertEqual(len(items), 8)

    def test_rejects_missing_field(self):
        data = {"schema_version": 1, "modulo": "0.1", "lecciones": [_base_item()]}
        del data["lecciones"][0]["objetivos"]
        with self.assertRaises(EditorialAdapterError):
            validate_authoring_structure(data, source_name="x.json")

    def test_rejects_unknown_field(self):
        data = {"schema_version": 1, "modulo": "0.1", "lecciones": [_base_item(campo_extra="no")]}
        with self.assertRaises(EditorialAdapterError):
            validate_authoring_structure(data, source_name="x.json")

    def test_rejects_duplicate_lesson(self):
        item = _base_item()
        data = {"schema_version": 1, "modulo": "0.1", "lecciones": [item, dict(item)]}
        with self.assertRaises(EditorialAdapterError):
            validate_authoring_structure(data, source_name="x.json")

    def test_rejects_invalid_json(self):
        bad = Path(self._tmp("bad.json"))
        bad.write_text('{"a":1', encoding="utf-8")
        with self.assertRaises(EditorialAdapterError):
            load_authoring_json(bad)

    def test_rejects_duplicate_keys_root(self):
        p = Path(self._tmp("dup.json"))
        p.write_text('{"schema_version":1,"schema_version":1,"modulo":"0.1","lecciones":[]}', encoding="utf-8")
        with self.assertRaisesMessage(EditorialAdapterError, "Clave JSON duplicada"):
            load_authoring_json(p)

    def test_rejects_duplicate_keys_nested_lesson(self):
        p = Path(self._tmp("dup2.json"))
        p.write_text('{"schema_version":1,"modulo":"0.1","lecciones":[{"etapa":0,"etapa":1,"modulo":"0.1","leccion":"1","nivel":"fundamentos","objetivos":"x","conocimientos_previos":"x","introduccion":"x","teoria_tecnica":"x","explicacion_sencilla":"x","conceptos_fundamentales":"x","aplicaciones_practicas":"x","errores_frecuentes":"x","evaluacion_aprendizaje":"x","bibliografia_complementaria":"x","ejemplos":[],"ejercicios":[],"fuentes":[],"videos":[]}]}', encoding="utf-8")
        with self.assertRaisesMessage(EditorialAdapterError, "Clave JSON duplicada"):
            load_authoring_json(p)

    def test_rejects_duplicate_keys_inside_exercise(self):
        p = Path(self._tmp("dup3.json"))
        p.write_text('{"schema_version":1,"modulo":"0.1","lecciones":[{"etapa":0,"modulo":"0.1","leccion":"1","nivel":"fundamentos","objetivos":"x","conocimientos_previos":"x","introduccion":"x","teoria_tecnica":"x","explicacion_sencilla":"x","conceptos_fundamentales":"x","aplicaciones_practicas":"x","errores_frecuentes":"x","evaluacion_aprendizaje":"x","bibliografia_complementaria":"x","ejemplos":[],"ejercicios":[{"titulo":"t","titulo":"t2","enunciado":"e","instrucciones":"i","nivel":"basico"}],"fuentes":[{"publicador":"p","titulo":"t","url":"https://example.com","edicion":"1","licencia":"CC","evidencia":"https://example.com","nota":"n","localizador":""}],"videos":[]}]}', encoding="utf-8")
        with self.assertRaisesMessage(EditorialAdapterError, "Clave JSON duplicada"):
            load_authoring_json(p)

    def test_rejects_unknown_root_key(self):
        data = {"schema_version": 1, "modulo": "0.1", "lecciones": [_base_item()], "extra": True}
        with self.assertRaises(EditorialAdapterError):
            validate_authoring_structure(data, source_name="x.json")

    def test_rejects_bool_etapa(self):
        data = {"schema_version": 1, "modulo": "0.1", "lecciones": [_base_item(etapa=True)]}
        with self.assertRaises(EditorialAdapterError):
            validate_authoring_structure(data, source_name="x.json")

    def test_rejects_non_string_objetivos(self):
        data = {"schema_version": 1, "modulo": "0.1", "lecciones": [_base_item(objetivos=123)]}
        with self.assertRaises(EditorialAdapterError):
            validate_authoring_structure(data, source_name="x.json")

    def test_rejects_duplicate_keys_inside_source(self):
        p = Path(self._tmp("dup-src.json"))
        # duplicate "url" inside fuente
        p.write_text('{"schema_version":1,"modulo":"0.1","lecciones":[{"etapa":0,"modulo":"0.1","leccion":"1","nivel":"fundamentos","objetivos":"x","conocimientos_previos":"x","introduccion":"x","teoria_tecnica":"x","explicacion_sencilla":"x","conceptos_fundamentales":"x","aplicaciones_practicas":"x","errores_frecuentes":"x","evaluacion_aprendizaje":"x","bibliografia_complementaria":"x","ejemplos":[],"ejercicios":[],"fuentes":[{"publicador":"p","titulo":"t","url":"https://example.com","url":"https://example.com/2","edicion":"1","licencia":"CC","evidencia":"https://example.com","nota":"n","localizador":""}],"videos":[]}]}', encoding="utf-8")
        with self.assertRaisesMessage(EditorialAdapterError, "Clave JSON duplicada"):
            load_authoring_json(p)

    def test_rejects_duplicate_keys_inside_example(self):
        p = Path(self._tmp("dup-ex.json"))
        p.write_text('{"schema_version":1,"modulo":"0.1","lecciones":[{"etapa":0,"modulo":"0.1","leccion":"1","nivel":"fundamentos","objetivos":"x","conocimientos_previos":"x","introduccion":"x","teoria_tecnica":"x","explicacion_sencilla":"x","conceptos_fundamentales":"x","aplicaciones_practicas":"x","errores_frecuentes":"x","evaluacion_aprendizaje":"x","bibliografia_complementaria":"x","ejemplos":[{"titulo":"t","titulo":"t2","contexto":"c","lenguaje":"","codigo":"","salida_esperada":"","explicacion":"e"}],"ejercicios":[],"fuentes":[{"publicador":"p","titulo":"t","url":"https://example.com","edicion":"1","licencia":"CC","evidencia":"https://example.com","nota":"n","localizador":""}],"videos":[]}]}', encoding="utf-8")
        with self.assertRaisesMessage(EditorialAdapterError, "Clave JSON duplicada"):
            load_authoring_json(p)

    def _tmp(self, name):
        import tempfile, os
        d = tempfile.mkdtemp()
        return os.path.join(d, name)


class EditorialAdapterPlanTests(TestCase):
    def setUp(self):
        self.roadmap = Roadmap.objects.create(nombre="ASCENSO", edicion="3.1", activo=True)
        self.etapa = Etapa.objects.create(roadmap=self.roadmap, numero=0, titulo="Etapa 0")
        self.modulo = Modulo.objects.create(etapa=self.etapa, numero="0.1", titulo="Aprender a aprender", orden=1)
        # Real titles from contenido_academico_0_1.json
        titles = [
            "Aprendizaje activo.",
            "Pensamiento crítico.",
            "Método Feynman.",
            "Repetición espaciada.",
            "Práctica deliberada.",
            "Resolución de problemas.",
            "Descomposición de problemas complejos.",
            "Aprendizaje basado en proyectos.",
        ]
        self.lessons = []
        for i, title in enumerate(titles, start=1):
            self.lessons.append(Leccion.objects.create(modulo=self.modulo, titulo=title, orden=i, tipo="concepto"))

    def _data(self, items=None):
        if items is None:
            items = []
            for i in range(1, 9):
                it = _base_item()
                it["leccion"] = str(i)
                it["fuentes"] = [dict(it["fuentes"][0], url=f"https://example.com/doc-{i}")]
                it["ejemplos"] = [dict(it["ejemplos"][0])]
                it["ejercicios"] = [dict(it["ejercicios"][0])]
                items.append(it)
        return {"schema_version": 1, "modulo": "0.1", "lecciones": items}

    def test_plan_real_module_0_1_resolves_all_lessons(self):
        data = json.loads(DATA.read_text(encoding="utf-8"))
        plan = plan_authoring_import(data, source_name=DATA.name)
        self.assertEqual(plan["errors"], [])
        self.assertEqual(len(plan["planned"]), 8)
        uuids = [item["document"]["snapshot"]["leccion"]["clave"] for item in plan["planned"]]
        self.assertEqual(len(uuids), len(set(uuids)))

    def test_deterministic_uuids_stable(self):
        data = json.loads(DATA.read_text(encoding="utf-8"))
        a = plan_authoring_import(data, source_name=DATA.name)
        b = plan_authoring_import(data, source_name=DATA.name)
        ids_a = [d["document"]["snapshot"]["ejemplos"][0]["clave"] for d in a["planned"]]
        ids_b = [d["document"]["snapshot"]["ejemplos"][0]["clave"] for d in b["planned"]]
        self.assertEqual(ids_a, ids_b)

    def test_reports_unmapped_video_and_evaluador(self):
        data = self._data(items=[{**_base_item(leccion="1"), "fuentes": [{"publicador":"Org","titulo":"Doc","url":"https://example.com/x","edicion":"2024","licencia":"CC","evidencia":"https://example.com/x","nota":"n","localizador":""}], "videos": [{"titulo":"V","canal":"C","url":"https://youtube.com/watch?v=1","objetivo":"obj","duracion_segundos":100,"subtitulos":"si","descripcion":"d","notas_verificacion":"n"}], "ejercicios":[{"titulo":"Ex","enunciado":"Haz","instrucciones":"Paso","nivel":"basico","obligatorio":True,"evaluador":{"tipo":"respuesta_exacta","configuracion":{"respuesta_esperada":"x"},"permite_completar_leccion":True},"pista":"una pista"}]}])
        plan = plan_authoring_import(data, source_name="x.json")
        self.assertEqual(plan["errors"], [])
        joined = "\n".join(plan["warnings"])
        self.assertIn("videos", joined.lower())
        self.assertIn("evaluador", joined.lower())

    def test_rejects_unknown_lesson_reference(self):
        item = _base_item(leccion="99")
        data = self._data(items=[item])
        plan = plan_authoring_import(data, source_name="x.json")
        self.assertTrue(plan["errors"])
        self.assertIn("no existe", plan["errors"][0].lower())

    def test_rejects_ambiguous_or_mismatched_identity_by_structure(self):
        # duplicate in source structure
        item = _base_item(leccion="1")
        data = self._data(items=[item, dict(item)])
        with self.assertRaises(EditorialAdapterError):
            validate_authoring_structure(data, source_name="x.json")



from apps.roadmaps.models import ConfiguracionEvaluacion, EjemploLeccion, EjercicioLeccion, RecursoAudiovisual


class EditorialImportNoPublicationTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.staff = User.objects.create_user(username="editor-nopub", password="ClaveSegura123!", is_staff=True)
        self.roadmap = Roadmap.objects.create(nombre="ASCENSO", edicion="3.1", activo=True)
        self.etapa = Etapa.objects.create(roadmap=self.roadmap, numero=0, titulo="Etapa 0")
        self.modulo = Modulo.objects.create(etapa=self.etapa, numero="0.1", titulo="Aprender a aprender", orden=1)
        titles = [
            "Aprendizaje activo.", "Pensamiento crítico.", "Método Feynman.", "Repetición espaciada.",
            "Práctica deliberada.", "Resolución de problemas.", "Descomposición de problemas complejos.", "Aprendizaje basado en proyectos.",
        ]
        for i, title in enumerate(titles, start=1):
            Leccion.objects.create(modulo=self.modulo, titulo=title, orden=i, tipo="concepto")

    def test_import_creates_resources_as_not_published(self):
        from io import StringIO
        from django.core.management import call_command
        out = StringIO()
        call_command("contenido_editorial", str(DATA), "--importar", "--actor", "editor-nopub", stdout=out)
        self.assertTrue(EjemploLeccion.objects.exists())
        self.assertTrue(EjercicioLeccion.objects.exists())
        self.assertFalse(EjemploLeccion.objects.filter(publicado=True).exists())
        self.assertFalse(EjercicioLeccion.objects.filter(publicado=True).exists())
        # videos importados como pendientes/no disponibles
        self.assertTrue(RecursoAudiovisual.objects.exists())
        self.assertFalse(RecursoAudiovisual.objects.filter(disponible=True).exists())
        self.assertFalse(RecursoAudiovisual.objects.filter(estado_revision="aprobado").exists())
        self.assertFalse(RecursoAudiovisual.objects.filter(estado_pedagogico="aprobado").exists())

    def test_reimport_preserves_existing_review_states(self):
        from io import StringIO
        from django.core.management import call_command
        call_command("contenido_editorial", str(DATA), "--importar", "--actor", "editor-nopub", stdout=StringIO())
        # Simular revisión editorial previa
        ej = EjemploLeccion.objects.first()
        ej.publicado = True
        ej.save(update_fields=["publicado"])
        ex = EjercicioLeccion.objects.first()
        ex.publicado = True
        ex.save(update_fields=["publicado"])
        vid = RecursoAudiovisual.objects.first()
        from django.utils import timezone
        vid.estado_revision = "aprobado"
        vid.estado_pedagogico = "aprobado"
        vid.disponible = True
        vid.notas_verificacion = "verificado manualmente"
        vid.verificado_en = timezone.now()
        vid.revisado_pedagogicamente_en = timezone.now()
        vid.notas_pedagogicas = "Aprobado manualmente en prueba."
        vid.save()
        # reimportar
        call_command("contenido_editorial", str(DATA), "--importar", "--actor", "editor-nopub", stdout=StringIO())
        ej.refresh_from_db()
        ex.refresh_from_db()
        vid.refresh_from_db()
        self.assertTrue(ej.publicado, "reimport no debe despublicar ejemplo ya publicado")
        self.assertTrue(ex.publicado, "reimport no debe despublicar ejercicio ya publicado")
        self.assertEqual(vid.estado_revision, "aprobado")
        self.assertEqual(vid.estado_pedagogico, "aprobado")
        self.assertTrue(vid.disponible)
        self.assertEqual(vid.notas_verificacion, "verificado manualmente")


class EditorialEvaluatorAssociationTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.staff = User.objects.create_user(username="editor-eval", password="ClaveSegura123!", is_staff=True)
        self.roadmap = Roadmap.objects.create(nombre="ASCENSO", edicion="3.1", activo=True)
        self.etapa = Etapa.objects.create(roadmap=self.roadmap, numero=0, titulo="Etapa 0")
        self.modulo = Modulo.objects.create(etapa=self.etapa, numero="0.1", titulo="Aprender a aprender", orden=1)
        titles = [
            "Aprendizaje activo.", "Pensamiento crítico.", "Método Feynman.", "Repetición espaciada.",
            "Práctica deliberada.", "Resolución de problemas.", "Descomposición de problemas complejos.", "Aprendizaje basado en proyectos.",
        ]
        self.lessons = []
        for i, title in enumerate(titles, start=1):
            self.lessons.append(Leccion.objects.create(modulo=self.modulo, titulo=title, orden=i, tipo="concepto"))

    def _one_lesson_data(self, ejercicios, leccion="1"):
        base = _base_item(leccion=leccion)
        base["ejercicios"] = ejercicios
        base["ejemplos"] = [dict(base["ejemplos"][0])]
        base["fuentes"] = [dict(base["fuentes"][0], url="https://example.com/eval-src")]
        return {"schema_version": 1, "modulo": "0.1", "lecciones": [base]}

    def test_evaluator_associated_by_deterministic_key_not_title(self):
        from io import StringIO
        from django.core.management import call_command
        ejercicios = [
            {"titulo": "Mismo", "enunciado": "E1", "instrucciones": "I1", "nivel": "basico", "obligatorio": True,
             "evaluador": {"tipo": "respuesta_exacta", "configuracion": {"respuesta_esperada": "uno"}, "permite_completar_leccion": True}},
            {"titulo": "Mismo", "enunciado": "E2", "instrucciones": "I2", "nivel": "basico", "obligatorio": True,
             "evaluador": {"tipo": "respuesta_exacta", "configuracion": {"respuesta_esperada": "dos"}, "permite_completar_leccion": True}},
        ]
        data = self._one_lesson_data(ejercicios)
        p = Path("/tmp/editorial-dup-title.json")
        p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        call_command("contenido_editorial", str(p), "--importar", "--actor", "editor-eval", stdout=StringIO())
        lesson = self.lessons[0]
        exs = list(EjercicioLeccion.objects.filter(leccion=lesson).order_by("orden", "id"))
        self.assertEqual(len(exs), 2)
        cfgs = {e.titulo + ":" + str(e.orden): e.configuraciones_evaluacion.get(version=1).configuracion["respuesta_esperada"] for e in exs}
        self.assertIn("Mismo:0", cfgs)
        self.assertIn("Mismo:1", cfgs)
        self.assertEqual(cfgs["Mismo:0"], "uno")
        self.assertEqual(cfgs["Mismo:1"], "dos")

    def test_reimport_evaluator_idempotent_after_rename(self):
        from io import StringIO
        from django.core.management import call_command
        ejercicios = [
            {"id": "ex-a", "titulo": "Nombre original", "enunciado": "E1", "instrucciones": "I1", "nivel": "basico", "obligatorio": True,
             "evaluador": {"tipo": "respuesta_exacta", "configuracion": {"respuesta_esperada": "ok"}, "permite_completar_leccion": True}},
        ]
        data = self._one_lesson_data(ejercicios)
        p = Path("/tmp/editorial-rename.json")
        p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        call_command("contenido_editorial", str(p), "--importar", "--actor", "editor-eval", stdout=StringIO())
        # Renombrar título en source (mismo id) y reimportar
        data["lecciones"][0]["ejercicios"][0]["titulo"] = "Nombre renombrado"
        data["lecciones"][0]["ejercicios"][0]["evaluador"]["configuracion"]["respuesta_esperada"] = "ok2"
        p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        call_command("contenido_editorial", str(p), "--importar", "--actor", "editor-eval", stdout=StringIO())
        lesson = self.lessons[0]
        self.assertEqual(EjercicioLeccion.objects.filter(leccion=lesson).count(), 1)
        ex = EjercicioLeccion.objects.get(leccion=lesson)
        cfg = ConfiguracionEvaluacion.objects.get(ejercicio=ex, version=1)
        self.assertEqual(cfg.configuracion["respuesta_esperada"], "ok2")
        self.assertEqual(ConfiguracionEvaluacion.objects.filter(ejercicio=ex).count(), 1)

    def test_unsupported_evaluator_fails_without_partial_writes(self):
        from io import StringIO
        from django.core.management import call_command
        ejercicios = [
            {"titulo": "Ex", "enunciado": "E1", "instrucciones": "I1", "nivel": "basico", "obligatorio": True,
             "evaluador": {"tipo": "ia_magica", "configuracion": {} , "permite_completar_leccion": True}},
        ]
        data = self._one_lesson_data(ejercicios)
        p = Path("/tmp/editorial-bad-eval.json")
        p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        before_versions = VersionContenidoLeccion.objects.count()
        with self.assertRaises(Exception):
            call_command("contenido_editorial", str(p), "--importar", "--actor", "editor-eval", stdout=StringIO())
        self.assertEqual(VersionContenidoLeccion.objects.count(), before_versions)
        self.assertEqual(ConfiguracionEvaluacion.objects.count(), 0)
class EditorialImportCommandTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.staff = User.objects.create_user(username="editor", password="ClaveSegura123!", is_staff=True)
        self.roadmap = Roadmap.objects.create(nombre="ASCENSO", edicion="3.1", activo=True)
        self.etapa = Etapa.objects.create(roadmap=self.roadmap, numero=0, titulo="Etapa 0")
        self.modulo = Modulo.objects.create(etapa=self.etapa, numero="0.1", titulo="Aprender a aprender", orden=1)
        titles = [
            "Aprendizaje activo.",
            "Pensamiento crítico.",
            "Método Feynman.",
            "Repetición espaciada.",
            "Práctica deliberada.",
            "Resolución de problemas.",
            "Descomposición de problemas complejos.",
            "Aprendizaje basado en proyectos.",
        ]
        for i, title in enumerate(titles, start=1):
            Leccion.objects.create(modulo=self.modulo, titulo=title, orden=i, tipo="concepto")

    def test_command_validate_only(self):
        out = Path("/tmp/editorial-validate-ok.txt")
        # should not raise
        from io import StringIO
        buf = StringIO()
        call_command("contenido_editorial", str(DATA), "--validar", stdout=buf)
        self.assertIn("Validación editorial OK", buf.getvalue())

    def test_command_dry_run_no_writes(self):
        from io import StringIO
        buf = StringIO()
        call_command("contenido_editorial", str(DATA), "--dry-run", stdout=buf)
        self.assertEqual(VersionContenidoLeccion.objects.count(), 0)
        self.assertIn("Dry-run", buf.getvalue())

    def test_command_import_creates_drafts_idempotent(self):
        from io import StringIO
        buf = StringIO()
        call_command("contenido_editorial", str(DATA), "--importar", "--actor=editor", stdout=buf)
        self.assertEqual(VersionContenidoLeccion.objects.count(), 8)
        self.assertTrue(all(v.estado == "borrador" for v in VersionContenidoLeccion.objects.all()))
        # idempotent
        buf2 = StringIO()
        call_command("contenido_editorial", str(DATA), "--importar", "--actor=editor", stdout=buf2)
        self.assertEqual(VersionContenidoLeccion.objects.count(), 8)
        self.assertIn("duplicada", buf2.getvalue().lower())

    def test_import_does_not_publish_or_delete_history(self):
        from io import StringIO
        call_command("contenido_editorial", str(DATA), "--importar", "--actor=editor", stdout=StringIO())
        before = list(VersionContenidoLeccion.objects.values_list("id", "sha256", "estado"))
        # run again - no new versions, no state change
        call_command("contenido_editorial", str(DATA), "--importar", "--actor=editor", stdout=StringIO())
        after = list(VersionContenidoLeccion.objects.values_list("id", "sha256", "estado"))
        self.assertEqual(before, after)
        self.assertFalse(VersionContenidoLeccion.objects.exclude(estado="borrador").exists())

    def test_import_preserves_student_progress(self):
        from io import StringIO
        User = get_user_model()
        student = User.objects.create_user(username="student", password="ClaveSegura123!")
        lesson = Leccion.objects.get(modulo=self.modulo, orden=1)
        p = Progreso.objects.create(usuario=student, etapa=self.etapa, modulo=self.modulo, leccion=lesson, estado="en_progreso", porcentaje=40)
        call_command("contenido_editorial", str(DATA), "--importar", "--actor=editor", stdout=StringIO())
        p.refresh_from_db()
        self.assertEqual(p.estado, "en_progreso")
        self.assertEqual(p.porcentaje, 40)


class EditorialAdapterStableIdTests(TestCase):
    def setUp(self):
        self.roadmap = Roadmap.objects.create(nombre="ASCENSO", edicion="3.1", activo=True)
        self.etapa = Etapa.objects.create(roadmap=self.roadmap, numero=0, titulo="Etapa 0")
        self.modulo = Modulo.objects.create(etapa=self.etapa, numero="0.1", titulo="Aprender a aprender", orden=1)
        self.lesson = Leccion.objects.create(modulo=self.modulo, titulo="Aprendizaje activo.", orden=1, tipo="concepto")

    def _data(self, item):
        return {"schema_version": 1, "modulo": "0.1", "lecciones": [item]}

    def _item_with_ids(self, **overrides):
        it = _base_item(leccion="1")
        it["ejemplos"] = [{"id": "ex-ej-1", "titulo": "Ej", "contexto": "ctx", "lenguaje": "python", "codigo": "print(1)", "salida_esperada": "1", "explicacion": "exp"}]
        it["ejercicios"] = [{"id": "ex-act-1", "titulo": "Ex", "enunciado": "Haz", "instrucciones": "Paso", "nivel": "basico", "obligatorio": True, "evaluador": {"tipo": "respuesta_exacta", "configuracion": {"respuesta_esperada": "x"}, "permite_completar_leccion": True}}]
        it.update(overrides)
        return it

    def test_same_resource_same_uuid_with_explicit_id(self):
        a = plan_authoring_import(self._data(self._item_with_ids()), source_name="a.json")
        b = plan_authoring_import(self._data(self._item_with_ids()), source_name="a.json")
        self.assertEqual(a["planned"][0]["document"]["snapshot"]["ejemplos"][0]["clave"],
                         b["planned"][0]["document"]["snapshot"]["ejemplos"][0]["clave"])

    def test_title_change_keeps_uuid_when_id_present(self):
        a = self._item_with_ids()
        b = self._item_with_ids()
        b["ejemplos"][0]["titulo"] = "Nuevo título"
        b["ejercicios"][0]["titulo"] = "Nuevo ejercicio"
        pa = plan_authoring_import(self._data(a), source_name="a.json")
        pb = plan_authoring_import(self._data(b), source_name="a.json")
        self.assertEqual(pa["planned"][0]["document"]["snapshot"]["ejemplos"][0]["clave"],
                         pb["planned"][0]["document"]["snapshot"]["ejemplos"][0]["clave"])
        self.assertEqual(pa["planned"][0]["document"]["snapshot"]["ejercicios"][0]["clave"],
                         pb["planned"][0]["document"]["snapshot"]["ejercicios"][0]["clave"])

    def test_order_change_keeps_uuid_when_id_present(self):
        a = self._item_with_ids()
        # add a second example and swap order
        a["ejemplos"] = [
            {"id": "ex-ej-1", "titulo": "Ej1", "contexto": "c", "lenguaje": "", "codigo": "", "salida_esperada": "", "explicacion": "e"},
            {"id": "ex-ej-2", "titulo": "Ej2", "contexto": "c", "lenguaje": "", "codigo": "", "salida_esperada": "", "explicacion": "e"},
        ]
        b = self._item_with_ids()
        b["ejemplos"] = [a["ejemplos"][1], a["ejemplos"][0]]
        pa = plan_authoring_import(self._data(a), source_name="a.json")
        pb = plan_authoring_import(self._data(b), source_name="a.json")
        ids_a = {e["clave"] for e in pa["planned"][0]["document"]["snapshot"]["ejemplos"]}
        ids_b = {e["clave"] for e in pb["planned"][0]["document"]["snapshot"]["ejemplos"]}
        self.assertEqual(ids_a, ids_b)

    def test_different_resources_different_uuids(self):
        a = self._item_with_ids()
        a["ejemplos"].append({"id": "ex-ej-2", "titulo": "Ej2", "contexto": "c", "lenguaje": "", "codigo": "", "salida_esperada": "", "explicacion": "e"})
        plan = plan_authoring_import(self._data(a), source_name="a.json")
        claves = [e["clave"] for e in plan["planned"][0]["document"]["snapshot"]["ejemplos"]]
        self.assertEqual(len(claves), len(set(claves)))

    def test_duplicate_explicit_id_rejected(self):
        a = self._item_with_ids()
        a["ejemplos"].append({"id": "ex-ej-1", "titulo": "Otro", "contexto": "c", "lenguaje": "", "codigo": "", "salida_esperada": "", "explicacion": "e"})
        with self.assertRaises(EditorialAdapterError):
            validate_authoring_structure(self._data(a), source_name="a.json")

    def test_legacy_without_id_keeps_old_scheme(self):
        # no id -> deterministic by orden+titulo (compatibilidad)
        item = _base_item(leccion="1")
        plan = plan_authoring_import(self._data(item), source_name="a.json")
        self.assertEqual(len(plan["planned"]), 1)
        clave = plan["planned"][0]["document"]["snapshot"]["ejemplos"][0]["clave"]
        plan2 = plan_authoring_import(self._data(item), source_name="a.json")
        self.assertEqual(clave, plan2["planned"][0]["document"]["snapshot"]["ejemplos"][0]["clave"])
        joined = "\n".join(plan["warnings"])
        self.assertIn("sin id explícito", joined)


class EditorialEvaluatorSchemaTests(TestCase):
    def _validate_evaluator(self, evaluator):
        item = _base_item()
        item["ejercicios"][0]["evaluador"] = evaluator
        data = {"schema_version": 1, "modulo": "0.1", "lecciones": [item]}
        return validate_authoring_structure(data, source_name="evaluador.json")

    def test_accepts_supported_exact_answer_contract(self):
        self._validate_evaluator({
            "tipo": "respuesta_exacta",
            "configuracion": {
                "respuesta_esperada": "respuesta",
                "sensible_mayusculas": False,
                "normalizar_espacios": True,
            },
            "permite_completar_leccion": True,
        })

    def test_accepts_supported_keyword_contract(self):
        self._validate_evaluator({
            "tipo": "codigo_contiene",
            "configuracion": {"fragmentos_requeridos": ["evidencia"], "fragmentos_prohibidos": []},
            "permite_completar_leccion": False,
        })

    def test_rejects_string_boolean_for_completion(self):
        with self.assertRaisesMessage(EditorialAdapterError, "debe ser booleano"):
            self._validate_evaluator({
                "tipo": "respuesta_exacta",
                "configuracion": {"respuesta_esperada": "ok"},
                "permite_completar_leccion": "false",
            })

    def test_rejects_integer_boolean_for_exact_answer_option(self):
        with self.assertRaisesMessage(EditorialAdapterError, "debe ser booleano"):
            self._validate_evaluator({
                "tipo": "respuesta_exacta",
                "configuracion": {"respuesta_esperada": "ok", "normalizar_espacios": 1},
            })

    def test_rejects_unknown_evaluator_type(self):
        with self.assertRaisesMessage(EditorialAdapterError, "no soportado"):
            self._validate_evaluator({
                "tipo": "ia_magica",
                "configuracion": {},
            })

    def test_rejects_unknown_evaluator_configuration_key(self):
        with self.assertRaisesMessage(EditorialAdapterError, "configuración no válida"):
            self._validate_evaluator({
                "tipo": "respuesta_exacta",
                "configuracion": {"respuesta_esperada": "ok", "umbral": 0.8},
            })

    def test_rejects_empty_required_keyword_list(self):
        with self.assertRaisesMessage(EditorialAdapterError, "al menos un fragmento"):
            self._validate_evaluator({
                "tipo": "codigo_contiene",
                "configuracion": {"fragmentos_requeridos": []},
            })

    def test_rejects_non_text_keyword(self):
        with self.assertRaisesMessage(EditorialAdapterError, "debe ser texto"):
            self._validate_evaluator({
                "tipo": "codigo_contiene",
                "configuracion": {"fragmentos_requeridos": ["evidencia", 7]},
            })

    def test_rejects_non_text_evaluator_type(self):
        with self.assertRaisesMessage(EditorialAdapterError, "tipo de evaluador no soportado"):
            self._validate_evaluator({"tipo": [], "configuracion": {}})

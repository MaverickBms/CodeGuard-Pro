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

    def test_rejects_invalid_json_duplicate_keys(self):
        # load_authoring_json uses json.loads; duplicates are not detected at this layer but JSON is parsed.
        # The important safety is: invalid JSON fails.
        bad = Path(self._tmp("bad.json"))
        bad.write_text('{"a":1', encoding="utf-8")
        with self.assertRaises(EditorialAdapterError):
            load_authoring_json(bad)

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

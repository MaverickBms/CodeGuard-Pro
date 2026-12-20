"""Contrato del quiz inicial del módulo 0.1.

El archivo es un borrador de autoría trazable; nunca debe publicarse por la
sola presencia en el repositorio.
"""
import json
from pathlib import Path

from django.test import SimpleTestCase


ROOT = Path(__file__).resolve().parents[3]
QUIZ_FILE = ROOT / "apps" / "roadmaps" / "data" / "quizzes.json"


class QuizModule01SeedTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with QUIZ_FILE.open(encoding="utf-8") as source:
            cls.payload = json.load(source)

    def test_default_seed_contains_one_module_01_draft(self):
        self.assertEqual(len(self.payload["quizzes"]), 1)
        quiz = self.payload["quizzes"][0]
        self.assertEqual(quiz["etapa_numero"], 0)
        self.assertEqual(quiz["modulo_numero"], "0.1")
        self.assertEqual(quiz["estado"], "borrador")
        self.assertEqual(quiz["tipo"], "quiz")

    def test_has_at_least_fifteen_non_placeholder_questions(self):
        quiz = self.payload["quizzes"][0]
        questions = quiz["preguntas"]
        self.assertGreaterEqual(len(questions), 15)
        orders = [question["orden"] for question in questions]
        self.assertEqual(orders, list(range(1, len(questions) + 1)))

        for question in questions:
            with self.subTest(orden=question["orden"]):
                self.assertTrue(question["enunciado"].strip())
                self.assertTrue(question["objetivo"].strip())
                self.assertTrue(question["contenido"].strip())
                self.assertTrue(question["fuente"].strip())
                self.assertTrue(question["retroalimentacion_base"].strip())
                self.assertNotIn("reemplazar", question["enunciado"].casefold())
                self.assertNotIn("ejemplo:", question["enunciado"].casefold())

    def test_selection_questions_have_one_correct_option(self):
        for question in self.payload["quizzes"][0]["preguntas"]:
            with self.subTest(orden=question["orden"]):
                self.assertEqual(question["formato"], "seleccion")
                options = question["datos_respuesta"]["opciones"]
                self.assertGreaterEqual(len(options), 4)
                self.assertEqual(sum(bool(option.get("correcta")) for option in options), 1)
                self.assertTrue(all(option.get("texto", "").strip() for option in options))

from django.test import SimpleTestCase

from apps.roadmaps.templatetags.lesson_markdown import render_lesson_markdown


class LessonMarkdownFilterTests(SimpleTestCase):
    def test_renders_headings_lists_emphasis_and_fenced_code(self):
        source = """### Objetivos

- Primero
- Segundo

**Importante**

\x60\x60\x60python
print(1)
\x60\x60\x60"""
        html = str(render_lesson_markdown(source))
        self.assertIn("<h3>Objetivos</h3>", html)
        self.assertIn("<ul>", html)
        self.assertIn("<strong>Importante</strong>", html)
        self.assertIn('class="language-python"', html)
        self.assertIn("print(1)", html)

    def test_elimina_html_peligroso_y_protocolos_no_seguros(self):
        source = '<script>alert("x")</script> [enlace](javascript:alert(1))'
        html = str(render_lesson_markdown(source))
        self.assertNotIn("<script", html)
        self.assertNotIn("javascript:", html)

    def test_valores_vacios_no_generan_bloques(self):
        self.assertEqual(render_lesson_markdown(""), "")
        self.assertEqual(render_lesson_markdown(None), "")

from pathlib import Path
from xml.etree import ElementTree

from django.template import Engine
from django.test import SimpleTestCase


ROOT = Path(__file__).resolve().parents[3]
TEMPLATES = ROOT / "templates"
ASSETS = ROOT / "static" / "images" / "experience"


class ExperienceRedesignContractTests(SimpleTestCase):
    def test_dashboard_styles_are_loaded_after_the_theme_layers(self):
        base = (TEMPLATES / "base.html").read_text(encoding="utf-8")
        self.assertLess(base.index("css/visual-system.css"), base.index("css/experience-redesign.css"))
        self.assertLess(base.index("css/theme-personalities.css"), base.index("css/dashboard-command-center.css"))

    def test_primary_workflows_use_their_current_compositions(self):
        expected = {
            "core/panel.html": ("cg-command-welcome", "dashboard-architecture.svg", "cg-command-metrics"),
            "roadmaps/lista.html": ("cg-roadmap-hero", "ascenso-path.svg", "cg-stage-card"),
            "roadmaps/leccion.html": ("cg-lesson-shell", "learning-studio.svg", "cg-lesson-toc"),
            "gamification/perfil.html": ("cg-gamification-hero", "learning-studio.svg", "cg-gamification-stats"),
        }
        for template_name, markers in expected.items():
            content = (TEMPLATES / template_name).read_text(encoding="utf-8")
            with self.subTest(template=template_name):
                for marker in markers:
                    self.assertIn(marker, content)

    def test_local_illustrations_are_valid_svg_documents(self):
        for asset_name in (
            "dashboard-architecture.svg",
            "ascenso-path.svg",
            "learning-studio.svg",
        ):
            with self.subTest(asset=asset_name):
                asset = ASSETS / asset_name
                self.assertTrue(asset.is_file())
                root = ElementTree.parse(asset).getroot()
                self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")

    def test_redesigned_templates_are_syntactically_parseable(self):
        engine = Engine(
            dirs=[str(TEMPLATES)],
            libraries={
                "static": "django.templatetags.static",
                "academic": "apps.roadmaps.templatetags.academic",
                "lesson_markdown": "apps.roadmaps.templatetags.lesson_markdown",
            },
        )
        for template_name in (
            "base.html",
            "core/panel.html",
            "roadmaps/lista.html",
            "roadmaps/leccion.html",
            "gamification/perfil.html",
        ):
            with self.subTest(template=template_name):
                engine.get_template(template_name)

    def test_experience_styles_keep_motion_accessible_and_assets_local(self):
        css = (ROOT / "static" / "css" / "experience-redesign.css").read_text(encoding="utf-8")
        self.assertIn("@media(prefers-reduced-motion:reduce)", css)
        self.assertNotIn("https://", css)
        self.assertNotIn("fonts.googleapis.com", css)

    def test_command_center_has_responsive_and_reduced_motion_rules(self):
        css = (ROOT / "static" / "css" / "dashboard-command-center.css").read_text(encoding="utf-8")
        self.assertIn(".cg-command-welcome", css)
        self.assertIn(".cg-command-metrics", css)
        self.assertIn("@media(max-width:600px)", css)
        self.assertIn("@media(prefers-reduced-motion:reduce)", css)
        self.assertNotIn("https://", css)
        self.assertEqual(css.count("{"), css.count("}"))

from pathlib import Path

from django.test import SimpleTestCase


ROOT = Path(__file__).resolve().parents[3]


class ThemeTechniquesStylesheetTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.stylesheet = (ROOT / "static" / "css" / "theme-techniques.css").read_text(encoding="utf-8")
        cls.base_template = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")

    def test_stylesheet_is_loaded_after_existing_theme_layers(self):
        links = [
            "css/theme-personalities.css",
            "css/dashboard-command-center.css",
            "css/theme-techniques.css",
        ]
        positions = [self.base_template.index(link) for link in links]
        self.assertEqual(positions, sorted(positions))

    def test_all_twelve_theme_techniques_are_present(self):
        themes = (
            "light", "dark", "high-contrast", "retro-pixel", "cyberpunk",
            "fantasy", "sci-fi", "warrior", "mage", "rogue", "paladin", "dark-mage",
        )
        for theme in themes:
            with self.subTest(theme=theme):
                self.assertIn(f'data-theme="{theme}"', self.stylesheet)

    def test_global_spacing_and_typographic_repairs_exist(self):
        for token in ("--cg-panel-space", "--cg-section-gap", "overflow-x:auto", "line-height:1.65"):
            with self.subTest(token=token):
                self.assertIn(token, self.stylesheet)

    def test_accessibility_and_reduced_motion_are_preserved(self):
        self.assertIn(":focus-visible", self.stylesheet)
        self.assertIn("prefers-reduced-motion:reduce", self.stylesheet)
        self.assertIn("min-height:48px", self.stylesheet)

    def test_no_external_assets_are_referenced(self):
        self.assertNotIn("https://", self.stylesheet)
        self.assertNotIn("http://", self.stylesheet)


    def test_lesson_content_precedes_compact_table_of_contents(self):
        self.assertIn(".cg-lesson-main { grid-column:1; grid-row:1;", self.stylesheet)
        self.assertIn(".cg-lesson-toc {\n  grid-column:2; grid-row:1;", self.stylesheet)
        self.assertIn("@media(max-width:1100px)", self.stylesheet)

    def test_light_theme_uses_warm_neutral_palette(self):
        self.assertIn("--cg-bg:#F3EFE8", self.stylesheet)
        self.assertIn("--cg-surface:#FFFCF7", self.stylesheet)
        self.assertIn("--cg-primary:#98564D", self.stylesheet)
        self.assertIn("--cg-theme-hero:linear-gradient(120deg,#34443D", self.stylesheet)

    def test_theme_bootstrap_runs_before_stylesheets(self):
        self.assertLess(
            self.base_template.index("js/theme-bootstrap.js"),
            self.base_template.index("css/bootstrap.min.css"),
        )
        self.assertNotIn('<body data-theme="light">', self.base_template)

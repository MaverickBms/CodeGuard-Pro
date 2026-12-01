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

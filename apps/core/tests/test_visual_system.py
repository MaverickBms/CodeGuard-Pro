from pathlib import Path

from django.test import SimpleTestCase


ROOT = Path(__file__).resolve().parents[3]
VISUAL_SYSTEM = ROOT / "static" / "css" / "visual-system.css"
BASE_TEMPLATE = ROOT / "templates" / "base.html"

THEMES = (
    "light",
    "dark",
    "high-contrast",
    "retro-pixel",
    "cyberpunk",
    "fantasy",
    "sci-fi",
    "warrior",
    "mage",
    "rogue",
    "paladin",
    "dark-mage",
)


class VisualSystemContractTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.css = VISUAL_SYSTEM.read_text(encoding="utf-8")
        cls.base_template = BASE_TEMPLATE.read_text(encoding="utf-8")

    def test_all_twelve_themes_have_an_art_direction(self):
        for theme in THEMES:
            with self.subTest(theme=theme):
                self.assertIn(f'html[data-theme="{theme}"]', self.css)

    def test_motion_respects_system_accessibility_preference(self):
        self.assertIn("@media (prefers-reduced-motion:reduce)", self.css)
        self.assertIn("animation: none !important", self.css)

    def test_visual_system_is_loaded_after_legacy_refinements(self):
        legacy = self.base_template.index("css/soft-modern.css")
        visual = self.base_template.index("css/visual-system.css")
        self.assertLess(legacy, visual)

    def test_each_theme_declares_its_own_typographic_and_surface_tokens(self):
        import re

        for theme in THEMES:
            with self.subTest(theme=theme):
                match = re.search(
                    rf'html\\[data-theme="{re.escape(theme)}"\\]\\s*\\{{([^}}]+)\\}}',
                    self.css,
                )
                self.assertIsNotNone(match, f"Missing theme block: {theme}")
                block = match.group(1)
                for token in (
                    "--cg-vs-font-body:",
                    "--cg-vs-font-heading:",
                    "--cg-vs-radius:",
                    "--cg-vs-page-bg:",
                ):
                    self.assertIn(token, block)

    def test_tablet_keeps_full_sidebar_and_mobile_uses_drawer(self):
        self.assertIn("Tablet keeps the full navigation", self.css)
        self.assertIn(".sidebar.mobile-open", self.css)
        self.assertIn("transform: translateX(-105%)", self.css)

    def test_visual_system_does_not_require_remote_assets(self):
        self.assertNotIn("fonts.googleapis.com", self.css)
        self.assertNotIn("fonts.gstatic.com", self.css)

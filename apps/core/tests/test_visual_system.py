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

    def test_visual_system_does_not_require_remote_assets(self):
        self.assertNotIn("fonts.googleapis.com", self.css)
        self.assertNotIn("fonts.gstatic.com", self.css)

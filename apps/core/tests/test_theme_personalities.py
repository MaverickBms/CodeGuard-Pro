from pathlib import Path
import re
from django.template import Engine
from django.test import SimpleTestCase


ROOT = Path(__file__).resolve().parents[3]
THEMES = (
    "light", "dark", "high-contrast", "retro-pixel", "cyberpunk", "fantasy",
    "sci-fi", "warrior", "mage", "rogue", "paladin", "dark-mage",
)


class ThemePersonalitiesContractTests(SimpleTestCase):
    def test_personality_stylesheet_precedes_the_page_specific_dashboard_layer(self):
        base = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")
        self.assertLess(base.index("css/experience-redesign.css"), base.index("css/theme-personalities.css"))
        self.assertLess(base.index("css/visual-system.css"), base.index("css/theme-personalities.css"))
        self.assertLess(base.index("css/theme-personalities.css"), base.index("css/dashboard-command-center.css"))

    def test_all_twelve_themes_have_explicit_personality_rules(self):
        css = (ROOT / "static" / "css" / "theme-personalities.css").read_text(encoding="utf-8")
        for theme in THEMES:
            with self.subTest(theme=theme):
                self.assertIn(f'html[data-theme="{theme}"]', css)
        self.assertIn("--cg-theme-page:", css)
        self.assertIn("--cg-theme-body-font:", css)
        self.assertIn("--cg-theme-heading-font:", css)
        self.assertIn("--cg-theme-card:", css)

    def test_local_font_files_are_declared_and_present(self):
        css = (ROOT / "static" / "css" / "theme-personalities.css").read_text(encoding="utf-8")
        for font_file in (
            "LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf",
            "LiberationSans-Italic.ttf", "Caladea-Regular.ttf",
            "Caladea-Bold.ttf", "Caladea-Italic.ttf",
        ):
            with self.subTest(font=font_file):
                self.assertIn(font_file, css)
                self.assertTrue((ROOT / "static" / "fonts" / font_file).is_file())

    def test_theme_hero_border_tokens_use_valid_border_shorthands(self):
        css = (ROOT / "static" / "css" / "theme-personalities.css").read_text(encoding="utf-8")
        values = re.findall(r"--cg-theme-hero-border:([^;]+);", css)
        self.assertTrue(values)
        for value in values:
            with self.subTest(border=value):
                self.assertRegex(value.strip(), r"^\d+px solid #[0-9a-fA-F]{3,8}$")

    def test_theme_stylesheet_has_balanced_blocks_and_no_remote_assets(self):
        css = (ROOT / "static" / "css" / "theme-personalities.css").read_text(encoding="utf-8")
        self.assertEqual(css.count("{"), css.count("}"))
        self.assertNotIn("https://", css)
        self.assertNotIn("fonts.googleapis.com", css)

    def test_theme_manager_applies_theme_to_both_css_roots(self):
        js = (ROOT / "static" / "js" / "codeguard.js").read_text(encoding="utf-8")
        self.assertIn("document.documentElement.setAttribute('data-theme', theme)", js)
        self.assertIn("document.body.setAttribute('data-theme', theme)", js)

    def test_base_template_still_parses(self):
        engine = Engine(
            dirs=[str(ROOT / "templates")],
            libraries={"static": "django.templatetags.static"},
        )
        engine.get_template("base.html")

from pathlib import Path

from django.test import SimpleTestCase


ROOT = Path(__file__).resolve().parents[3]


class ArcaneTechInterfaceTests(SimpleTestCase):
    def test_arcane_layer_is_loaded_after_the_existing_dashboard_layers(self):
        base = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")
        for stylesheet in (
            "css/experience-redesign.css",
            "css/arcane-tech.css",
        ):
            self.assertIn(stylesheet, base)
        self.assertLess(
            base.index("css/experience-redesign.css"),
            base.index("css/arcane-tech.css"),
        )

    def test_mobile_dock_keeps_primary_destinations_available(self):
        base = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")
        for fragment in (
            'class="cg-mobile-dock"',
            "core:panel",
            "request.resolver_match.url_name == 'panel'",
            "roadmaps:lista",
            "gamification:lost_kingdom",
            "library:lista",
            'aria-label="Accesos principales"',
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, base)

    def test_arcane_stylesheet_is_local_and_has_reduced_motion_support(self):
        css = (ROOT / "static" / "css" / "arcane-tech.css").read_text(encoding="utf-8")
        self.assertEqual(css.count("{"), css.count("}"))
        self.assertIn("@media(prefers-reduced-motion:reduce)", css)
        self.assertIn(":focus-visible", css)
        self.assertNotIn("https://", css)
        self.assertNotIn("http://", css)

    def test_mobile_navigation_is_hidden_until_compact_breakpoint(self):
        css = (ROOT / "static" / "css" / "arcane-tech.css").read_text(encoding="utf-8")
        self.assertIn(".cg-mobile-dock{display:none}", css)
        self.assertIn("@media(max-width:760px)", css)
        self.assertIn(".cg-mobile-dock{position:fixed", css)


    def test_arcane_visual_language_covers_academic_and_game_screens(self):
        css = (ROOT / "static" / "css" / "arcane-tech.css").read_text(encoding="utf-8")
        for selector in (
            ".cg-roadmap-hero",
            ".cg-roadmap-overview",
            ".cg-stage-card",
            ".etapa-hero",
            ".modulo-card",
            ".mundo-topbar",
            ".mundo-stage-wrap",
            ".mundo-sidebar",
            ".cg-lesson-shell",
            ".cg-lesson-toc",
            ".quiz-form",
            ".cg-pagination",
            ".form-control:focus",
            ".modal-content",
            ".dropdown-menu",
            ".cg-mobile-dock a[aria-current=page]",
        ):
            with self.subTest(selector=selector):
                self.assertIn(selector, css)

    def test_arcane_styles_use_theme_tokens_instead_of_fixed_theme_colors(self):
        css = (ROOT / "static" / "css" / "arcane-tech.css").read_text(encoding="utf-8")
        self.assertIn("var(--cg-surface)", css)
        self.assertIn("var(--cg-text)", css)
        self.assertIn("var(--cg-primary)", css)
        self.assertIn("var(--cg-accent)", css)

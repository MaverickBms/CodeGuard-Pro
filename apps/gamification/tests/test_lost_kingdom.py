import json

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.gamification.models import PartidaLostKingdom


@override_settings(AUTH_DISABLED=False)
class LostKingdomIntegrationTests(TestCase):
    def setUp(self):
        self.usuario = get_user_model().objects.create_user(
            username="lost-kingdom-player", password="ClaveSegura123!"
        )
        self.client.force_login(self.usuario)

    def test_game_entry_is_inside_gamification(self):
        response = self.client.get(reverse("gamification:lost_kingdom"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "THE LOST KINGDOM")
        self.assertContains(response, "lost-kingdom-canvas")
        self.assertTrue(PartidaLostKingdom.objects.filter(usuario=self.usuario).exists())

    def test_save_persists_only_allowlisted_game_state(self):
        payload = {
            "version": 1, "x": 420, "y": 330, "hp": 90, "xp": 25, "level": 1,
            "talkedAda": True, "talkedElyra": False, "runes": 1,
            "academic_approved": True, "coins": 999999,
        }
        response = self.client.post(
            reverse("gamification:guardar_lost_kingdom"),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        partida = PartidaLostKingdom.objects.get(usuario=self.usuario)
        self.assertEqual(partida.estado["x"], 420)
        self.assertEqual(partida.estado["runes"], 1)
        self.assertNotIn("academic_approved", partida.estado)
        self.assertNotIn("coins", partida.estado)

    def test_save_rejects_unknown_schema_version_and_invalid_numeric_fields(self):
        bad_version = self.client.post(
            reverse("gamification:guardar_lost_kingdom"),
            data=json.dumps({"version": 99}),
            content_type="application/json",
        )
        bad_value = self.client.post(
            reverse("gamification:guardar_lost_kingdom"),
            data=json.dumps({"version": 1, "hp": "infinito"}),
            content_type="application/json",
        )
        self.assertEqual(bad_version.status_code, 400)
        self.assertEqual(bad_value.status_code, 400)
        self.assertFalse(PartidaLostKingdom.objects.filter(usuario=self.usuario).exists())

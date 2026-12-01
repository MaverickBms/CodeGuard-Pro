from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.ethics.models import AceptacionEtica


class EthicsViewsTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="ethics-user", password="ClaveSegura123!"
        )
        self.client.force_login(self.user)

    def test_lista_etica_responde(self):
        resp = self.client.get(reverse("ethics:lista"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Ética")
        self.assertContains(resp, "Pendiente de aceptación")

    def test_aceptar_registra(self):
        resp = self.client.post(reverse("ethics:aceptar"), {"acepto": "1"})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(AceptacionEtica.objects.filter(usuario=self.user).count(), 1)
        resp2 = self.client.get(reverse("ethics:lista"))
        self.assertContains(resp2, "Aceptación registrada")

    def test_aceptar_idempotente(self):
        self.client.post(reverse("ethics:aceptar"), {"acepto": "1"})
        self.client.post(reverse("ethics:aceptar"), {"acepto": "1"})
        self.assertEqual(
            AceptacionEtica.objects.filter(usuario=self.user, version_guia="1.1").count(), 1
        )

    def test_aceptar_sin_checkbox(self):
        resp = self.client.post(reverse("ethics:aceptar"), {})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(AceptacionEtica.objects.filter(usuario=self.user).count(), 0)

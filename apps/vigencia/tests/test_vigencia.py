from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.roadmaps.models import FuenteConocimiento


class VigenciaViewsTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="vigencia-user", password="ClaveSegura123!"
        )
        self.client.force_login(self.user)
        FuenteConocimiento.objects.create(
            publicador="OWASP",
            titulo="ASVS",
            url_canonica="https://owasp.org/asvs",
            estado_revision_licencia="solo_referencia",
            activa=True,
        )
        FuenteConocimiento.objects.create(
            publicador="NIST",
            titulo="SSDF",
            url_canonica="https://nist.gov/ssdf",
            estado_revision_licencia="pendiente",
            activa=True,
        )

    def test_lista_vigencia_responde(self):
        resp = self.client.get(reverse("vigencia:lista"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Vigencia")
        self.assertContains(resp, "OWASP")
        self.assertContains(resp, "NIST")

    def test_filtro_estado_licencia(self):
        resp = self.client.get(reverse("vigencia:lista"), {"estado": "pendiente"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "NIST")
        self.assertNotContains(resp, "ASVS")

    def test_busqueda_fuente(self):
        resp = self.client.get(reverse("vigencia:lista"), {"q": "OWASP"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "ASVS")
        self.assertNotContains(resp, "SSDF")

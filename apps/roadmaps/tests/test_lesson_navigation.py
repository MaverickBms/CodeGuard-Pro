"""Pruebas de navegación académica entre lecciones y CTA de continuación."""
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.roadmaps.models import Etapa, Leccion, Modulo, Progreso, Roadmap

User = get_user_model()


class LessonNavigationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="nav-user", password="ClaveSegura123!"
        )
        self.user.es_propietario_local = True
        self.user.save(update_fields=["es_propietario_local"])
        self.roadmap = Roadmap.objects.create(nombre="ASCENSO nav", edicion="3.1", activo=True)
        self.etapa = Etapa.objects.create(roadmap=self.roadmap, numero=0, titulo="Fundamentos")
        self.modulo = Modulo.objects.create(etapa=self.etapa, numero="0.1", titulo="Aprender a aprender", orden=1)
        self.l1 = Leccion.objects.create(modulo=self.modulo, titulo="Lección 1", orden=1)
        self.l2 = Leccion.objects.create(modulo=self.modulo, titulo="Lección 2", orden=2)
        self.l3 = Leccion.objects.create(modulo=self.modulo, titulo="Lección 3", orden=3)

    @override_settings(AUTH_DISABLED=True)
    def test_leccion_muestra_navegacion_anterior_siguiente(self):
        resp = self.client.get(reverse("roadmaps:leccion_detalle", args=[self.l2.id]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Anterior:")
        self.assertContains(resp, "Siguiente:")
        self.assertContains(resp, reverse("roadmaps:leccion_detalle", args=[self.l1.id]))
        self.assertContains(resp, reverse("roadmaps:leccion_detalle", args=[self.l3.id]))

    @override_settings(AUTH_DISABLED=True)
    def test_primera_leccion_no_muestra_anterior(self):
        resp = self.client.get(reverse("roadmaps:leccion_detalle", args=[self.l1.id]))
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, "Anterior:")
        self.assertContains(resp, "Siguiente:")

    @override_settings(AUTH_DISABLED=True)
    def test_ultima_leccion_muestra_finalizar(self):
        resp = self.client.get(reverse("roadmaps:leccion_detalle", args=[self.l3.id]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Anterior:")
        self.assertContains(resp, "Finalizar y volver a la etapa")
        self.assertNotContains(resp, "Siguiente:")

    @override_settings(AUTH_DISABLED=True)
    def test_detalle_etapa_muestra_cta_continuar(self):
        resp = self.client.get(reverse("roadmaps:detalle", args=[self.etapa.numero]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Continuar aprendizaje")
        self.assertContains(resp, "Empezar")
        self.assertContains(resp, reverse("roadmaps:leccion_detalle", args=[self.l1.id]))

    @override_settings(AUTH_DISABLED=True)
    def test_detalle_etapa_cta_apunta_a_leccion_pendiente(self):
        Progreso.objects.create(
            usuario=self.user,
            etapa=self.etapa,
            modulo=self.modulo,
            leccion=self.l1,
            estado="completado",
            porcentaje=100,
        )
        resp = self.client.get(reverse("roadmaps:detalle", args=[self.etapa.numero]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Continuar")
        self.assertContains(resp, reverse("roadmaps:leccion_detalle", args=[self.l2.id]))
        self.assertNotContains(resp, "Empezar")

    @override_settings(AUTH_DISABLED=True)
    def test_leccion_detalle_numero_de_consultas_acotado(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext
        # prewarm
        self.client.get(reverse("roadmaps:leccion_detalle", args=[self.l2.id]))
        with CaptureQueriesContext(connection) as ctx:
            resp = self.client.get(reverse("roadmaps:leccion_detalle", args=[self.l2.id]))
        self.assertEqual(resp.status_code, 200)
        # Límite generoso pero acotado: no debe cargar todo el roadmap en memoria
        # ni escalar con el número de lecciones (solo vecinos + progreso + contenido).
        self.assertLessEqual(len(ctx), 45)

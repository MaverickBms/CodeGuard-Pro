from django.test import TestCase, override_settings
from django.urls import reverse

from apps.roadmaps.models import ContenidoLeccion, Etapa, Leccion, Modulo, Roadmap


@override_settings(AUTH_DISABLED=True)
class ExplorarAprendizajeViewTests(TestCase):
    def setUp(self):
        roadmap = Roadmap.objects.create(nombre="ASCENSO test", edicion="test")
        etapa = Etapa.objects.create(
            roadmap=roadmap, numero=0, titulo="Fundamentos de programación"
        )
        modulo = Modulo.objects.create(
            etapa=etapa, numero="0.1", titulo="Programación inicial"
        )
        self.publicada = Leccion.objects.create(
            modulo=modulo, titulo="Variables en Java", descripcion="Declaración y uso."
        )
        ContenidoLeccion.objects.create(
            leccion=self.publicada,
            teoria_tecnica="Una variable referencia un valor.",
            explicacion_sencilla="Es un nombre asociado a un dato.",
            publicado=True,
        )
        self.borrador = Leccion.objects.create(
            modulo=modulo, titulo="Java avanzado en preparación"
        )
        ContenidoLeccion.objects.create(
            leccion=self.borrador,
            teoria_tecnica="Contenido todavía no publicado.",
            explicacion_sencilla="Borrador editorial.",
            publicado=False,
        )

    def test_muestra_las_tres_modalidades_de_aprendizaje(self):
        response = self.client.get(reverse("roadmaps:explorar_aprendizaje"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Seguir ASCENSO")
        self.assertContains(response, "Elegir especialización")
        self.assertContains(response, "Aprender algo específico")

    def test_catalogo_solo_muestra_lecciones_con_contenido_publicado(self):
        response = self.client.get(reverse("roadmaps:explorar_aprendizaje"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Variables en Java")
        self.assertNotContains(response, "Java avanzado en preparación")

    def test_busqueda_especifica_filtra_sobre_contenido_publicado(self):
        response = self.client.get(
            reverse("roadmaps:explorar_aprendizaje"), {"q": "Java"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Variables en Java")
        self.assertNotContains(response, "Java avanzado en preparación")
        self.assertContains(response, "resultado(s)")

    def test_busqueda_sin_resultados_explica_estado_editorial(self):
        response = self.client.get(
            reverse("roadmaps:explorar_aprendizaje"), {"q": "Rust"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No encontramos contenido publicado")
        self.assertContains(response, "todavía no tenga una lección publicada")

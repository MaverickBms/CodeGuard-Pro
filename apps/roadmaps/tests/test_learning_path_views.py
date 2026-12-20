from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.roadmaps.learning_paths import publicar_version_ruta
from apps.roadmaps.models import (
    ContenidoLeccion,
    EjemploLeccion,
    EjercicioLeccion,
    Etapa,
    InscripcionRuta,
    Leccion,
    Modulo,
    PasoRuta,
    Roadmap,
    RutaAprendizaje,
    VersionRuta,
)


@override_settings(AUTH_DISABLED=False)
class LearningPathViewsTests(TestCase):
    def _crear_contenido_completo(self, leccion):
        ContenidoLeccion.objects.create(
            leccion=leccion,
            objetivos_aprendizaje="Identificar y aplicar los conceptos fundamentales de la lección.",
            conocimientos_previos="Conocimientos básicos de programación y uso del navegador.",
            introduccion=("Esta introducción sitúa el concepto, su propósito y el problema que resuelve. " * 3),
            teoria_tecnica=("Explicación técnica rigurosa con definiciones, comportamiento, reglas y casos de uso verificables. " * 5),
            explicacion_sencilla=("Explicación gradual con una analogía concreta y vocabulario accesible para principiantes. " * 3),
            conceptos_fundamentales=("Concepto, terminología, sintaxis, reglas, límites y relaciones con otros elementos del tema. " * 4),
            aplicaciones_practicas=("Aplicación en un escenario realista, con decisiones justificadas y resultado comprobable. " * 3),
            evaluacion_aprendizaje=("El estudiante demuestra el objetivo mediante una tarea observable y criterios de aceptación. " * 3),
            bibliografia_complementaria="Documentación oficial del tema y especificación técnica aplicable.",
            publicado=True,
        )
        EjemploLeccion.objects.create(
            leccion=leccion,
            titulo="Ejemplo guiado",
            contexto="Caso de uso pequeño y verificable.",
            codigo="const resultado = 2 + 2;",
            salida_esperada="4",
            explicacion="Se analiza cada instrucción y se justifica el resultado.",
        )
        EjercicioLeccion.objects.create(
            leccion=leccion,
            titulo="Práctica de aplicación",
            enunciado="Construye una solución que aplique el concepto explicado.",
            instrucciones="Implementa, ejecuta y comprueba el resultado esperado.",
        )

    def setUp(self):
        self.usuario = get_user_model().objects.create_user(
            username="path-view-student", password="ClaveSegura123!"
        )
        self.client.force_login(self.usuario)
        self.roadmap = Roadmap.objects.create(
            nombre="ASCENSO views", edicion="views-test"
        )
        self.etapa = Etapa.objects.create(
            roadmap=self.roadmap, numero=0, titulo="Fundamentos web"
        )
        self.modulo = Modulo.objects.create(
            etapa=self.etapa, numero="0.1", titulo="HTML"
        )
        self.leccion = Leccion.objects.create(
            modulo=self.modulo, titulo="Estructura HTML"
        )
        self._crear_contenido_completo(self.leccion)
        self.ruta = RutaAprendizaje.objects.create(
            slug="frontend-views",
            titulo="Frontend Developer",
            resumen="Construye interfaces web.",
            descripcion="Aprende a crear interfaces web.",
            objetivo="Construir interfaces accesibles y mantenibles.",
            roadmap=self.roadmap,
            tipo="especializacion",
            estado="planificada",
        )
        self.version = VersionRuta.objects.create(ruta=self.ruta, numero=1)
        PasoRuta.objects.create(
            version=self.version, orden=1, leccion=self.leccion, obligatorio=True
        )
        publicar_version_ruta(self.version)

    def test_catalogo_muestra_rutas_publicadas_y_enlace_a_detalle(self):
        response = self.client.get(reverse("roadmaps:explorar_aprendizaje"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Frontend Developer")
        self.assertContains(
            response,
            reverse("roadmaps:ruta_detalle", kwargs={"slug": self.ruta.slug}),
        )
        self.assertNotContains(response, "Especializaciones en preparación")

    def test_detalle_solo_expone_ruta_publicada_y_sus_pasos(self):
        response = self.client.get(
            reverse("roadmaps:ruta_detalle", kwargs={"slug": self.ruta.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Frontend Developer")
        self.assertContains(response, "Estructura HTML")
        self.assertContains(response, "Comenzar esta ruta")
        self.assertContains(response, "prerrequisitos oficiales de ASCENSO")

    def test_inscripcion_web_crea_matricula_principal_sin_progreso_duplicado(self):
        response = self.client.post(
            reverse("roadmaps:inscribirse_ruta", kwargs={"slug": self.ruta.slug}),
            {"principal": "1"},
        )
        self.assertRedirects(
            response, reverse("roadmaps:ruta_detalle", kwargs={"slug": self.ruta.slug})
        )
        inscripcion = InscripcionRuta.objects.get(
            usuario=self.usuario, version=self.version
        )
        self.assertEqual(inscripcion.estado, "activa")
        self.assertTrue(inscripcion.principal)
        self.assertEqual(self.usuario.progresos_roadmap.count(), 0)

    def test_pausar_y_reanudar_matricula_desde_detalle(self):
        self.client.post(
            reverse("roadmaps:inscribirse_ruta", kwargs={"slug": self.ruta.slug}),
            {"principal": "1"},
        )
        inscripcion = InscripcionRuta.objects.get(
            usuario=self.usuario, version=self.version
        )
        response = self.client.post(
            reverse("roadmaps:pausar_ruta", kwargs={"slug": self.ruta.slug}),
            {"inscripcion_id": str(inscripcion.pk)},
        )
        self.assertRedirects(
            response, reverse("roadmaps:ruta_detalle", kwargs={"slug": self.ruta.slug})
        )
        inscripcion = InscripcionRuta.objects.get(
            usuario=self.usuario, version=self.version
        )
        self.assertEqual(inscripcion.estado, "pausada")
        self.assertFalse(inscripcion.principal)

        self.client.post(
            reverse("roadmaps:inscribirse_ruta", kwargs={"slug": self.ruta.slug}),
            {"principal": "1"},
        )
        inscripcion.refresh_from_db()
        self.assertEqual(inscripcion.estado, "activa")
        self.assertTrue(inscripcion.principal)

    def test_usuario_no_puede_pausar_matricula_de_otra_persona(self):
        self.client.post(
            reverse("roadmaps:inscribirse_ruta", kwargs={"slug": self.ruta.slug}),
            {"principal": "1"},
        )
        inscripcion = InscripcionRuta.objects.get(
            usuario=self.usuario, version=self.version
        )
        otro_usuario = get_user_model().objects.create_user(
            username="other-path-student", password="ClaveSegura123!"
        )
        self.client.force_login(otro_usuario)
        response = self.client.post(
            reverse("roadmaps:pausar_ruta", kwargs={"slug": self.ruta.slug}),
            {"inscripcion_id": str(inscripcion.pk)},
        )
        self.assertEqual(response.status_code, 404)
        inscripcion.refresh_from_db()
        self.assertEqual(inscripcion.estado, "activa")

    def test_ruta_no_publicada_no_es_accesible(self):
        self.ruta.estado = "planificada"
        self.ruta.version_activa = None
        self.ruta.save()
        response = self.client.get(
            reverse("roadmaps:ruta_detalle", kwargs={"slug": self.ruta.slug})
        )
        self.assertEqual(response.status_code, 404)

    def test_ruta_archivada_sigue_accesible_para_matricula_activa(self):
        self.client.post(
            reverse("roadmaps:inscribirse_ruta", kwargs={"slug": self.ruta.slug}),
            {"principal": "1"},
        )
        self.ruta.estado = "archivada"
        self.ruta.save()

        response = self.client.get(
            reverse("roadmaps:ruta_detalle", kwargs={"slug": self.ruta.slug})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Esta ruta está archivada")
        self.assertContains(response, "Estructura HTML")
        self.assertContains(response, "Matrícula activa")
        self.assertNotContains(response, "Comenzar esta ruta")

    def test_ruta_archivada_no_es_visible_para_usuario_sin_matricula(self):
        self.ruta.estado = "archivada"
        self.ruta.save()

        response = self.client.get(
            reverse("roadmaps:ruta_detalle", kwargs={"slug": self.ruta.slug})
        )

        self.assertEqual(response.status_code, 404)

    def test_ruta_archivada_permite_reanudar_solo_la_matricula_pausada_existente(self):
        self.client.post(
            reverse("roadmaps:inscribirse_ruta", kwargs={"slug": self.ruta.slug}),
            {"principal": "1"},
        )
        inscripcion = InscripcionRuta.objects.get(
            usuario=self.usuario, version=self.version
        )
        self.client.post(
            reverse("roadmaps:pausar_ruta", kwargs={"slug": self.ruta.slug}),
            {"inscripcion_id": str(inscripcion.pk)},
        )
        self.ruta.estado = "archivada"
        self.ruta.save()

        detalle = self.client.get(
            reverse("roadmaps:ruta_detalle", kwargs={"slug": self.ruta.slug})
        )
        self.assertEqual(detalle.status_code, 200)
        self.assertContains(detalle, "Reanudar ruta")

        response = self.client.post(
            reverse("roadmaps:inscribirse_ruta", kwargs={"slug": self.ruta.slug}),
            {"principal": "1"},
        )

        self.assertRedirects(
            response, reverse("roadmaps:ruta_detalle", kwargs={"slug": self.ruta.slug})
        )
        inscripcion.refresh_from_db()
        self.assertEqual(inscripcion.estado, "activa")
        self.assertEqual(inscripcion.version_id, self.version.id)

    def test_ruta_archivada_no_acepta_matricula_nueva(self):
        self.ruta.estado = "archivada"
        self.ruta.save()

        response = self.client.post(
            reverse("roadmaps:inscribirse_ruta", kwargs={"slug": self.ruta.slug}),
            {"principal": "1"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(
            InscripcionRuta.objects.filter(
                usuario=self.usuario, version=self.version
            ).exists()
        )

    def test_ruta_archivada_conserva_consulta_de_matricula_completada(self):
        InscripcionRuta.objects.create(
            usuario=self.usuario,
            version=self.version,
            estado="completada",
            principal=False,
            completada_en=timezone.now(),
        )
        self.ruta.estado = "archivada"
        self.ruta.save()

        response = self.client.get(
            reverse("roadmaps:ruta_detalle", kwargs={"slug": self.ruta.slug})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ruta completada")
        self.assertContains(response, "Estructura HTML")
        self.assertNotContains(response, "Comenzar esta ruta")

    def test_matricula_pausada_conserva_version_anterior_al_publicar_otra(self):
        self.client.post(
            reverse("roadmaps:inscribirse_ruta", kwargs={"slug": self.ruta.slug}),
            {"principal": "1"},
        )
        self.client.post(
            reverse("roadmaps:pausar_ruta", kwargs={"slug": self.ruta.slug})
        )

        etapa2 = Etapa.objects.create(
            roadmap=self.roadmap, numero=1, titulo="JavaScript"
        )
        modulo2 = Modulo.objects.create(
            etapa=etapa2, numero="1.1", titulo="Fundamentos JS"
        )
        leccion2 = Leccion.objects.create(
            modulo=modulo2, titulo="Variables JS"
        )
        self._crear_contenido_completo(leccion2)
        version2 = VersionRuta.objects.create(ruta=self.ruta, numero=2)
        PasoRuta.objects.create(
            version=version2, orden=1, leccion=leccion2, obligatorio=True
        )
        publicar_version_ruta(version2)

        response = self.client.get(
            reverse("roadmaps:ruta_detalle", kwargs={"slug": self.ruta.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Estructura HTML")
        self.assertNotContains(response, "Variables JS")
        self.assertContains(response, "versión anterior")

        self.client.post(
            reverse("roadmaps:inscribirse_ruta", kwargs={"slug": self.ruta.slug}),
            {"principal": "1"},
        )
        inscripcion = InscripcionRuta.objects.get(
            usuario=self.usuario, version=self.version
        )
        self.assertEqual(inscripcion.estado, "activa")

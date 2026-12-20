from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.roadmaps.learning_paths import (
    calcular_progreso_ruta,
    establecer_ruta_principal,
    inscribir_en_ruta,
    pausar_inscripcion,
    publicar_version_ruta,
)
from apps.roadmaps.models import (
    ContenidoLeccion,
    EjemploLeccion,
    EjercicioLeccion,
    Etapa,
    InscripcionRuta,
    Leccion,
    Modulo,
    PasoRuta,
    Progreso,
    Roadmap,
    RutaAprendizaje,
    VersionRuta,
)


class LearningPathDomainTests(TestCase):
    def setUp(self):
        self.usuario = get_user_model().objects.create_user(
            username="path-student", password="ClaveSegura123!"
        )
        self.roadmap = Roadmap.objects.create(
            nombre="ASCENSO test", edicion="test-paths"
        )
        self.etapa = Etapa.objects.create(
            roadmap=self.roadmap, numero=0, titulo="Fundamentos"
        )
        self.modulo = Modulo.objects.create(
            etapa=self.etapa, numero="0.1", titulo="Programación"
        )
        self.leccion = Leccion.objects.create(
            modulo=self.modulo, titulo="Variables"
        )
        self.ruta = RutaAprendizaje.objects.create(
            slug="frontend-test",
            titulo="Frontend Developer",
            resumen="Construcción de interfaces web.",
            objetivo="Crear interfaces web accesibles.",
            roadmap=self.roadmap,
            tipo="especializacion",
            estado="planificada",
        )
        self.version = VersionRuta.objects.create(
            ruta=self.ruta, numero=1, estado="borrador"
        )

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

    def _publicar_con_leccion(self):
        self._crear_contenido_completo(self.leccion)
        paso = PasoRuta.objects.create(
            version=self.version, orden=1, leccion=self.leccion, obligatorio=True
        )
        version = publicar_version_ruta(self.version)
        return paso, version

    def _crear_ruta_publicada(self, slug, numero_etapa):
        etapa = Etapa.objects.create(
            roadmap=self.roadmap,
            numero=numero_etapa,
            titulo=f"Etapa {numero_etapa}",
        )
        modulo = Modulo.objects.create(
            etapa=etapa, numero=f"{numero_etapa}.1", titulo="Módulo de prueba"
        )
        leccion = Leccion.objects.create(
            modulo=modulo, titulo=f"Lección de {slug}"
        )
        self._crear_contenido_completo(leccion)
        ruta = RutaAprendizaje.objects.create(
            slug=slug,
            titulo=f"Ruta {slug}",
            resumen="Ruta de prueba.",
            objetivo="Objetivo de prueba.",
            roadmap=self.roadmap,
            estado="planificada",
        )
        version = VersionRuta.objects.create(ruta=ruta, numero=1)
        PasoRuta.objects.create(version=version, orden=1, leccion=leccion)
        return publicar_version_ruta(version)

    def test_paso_exige_exactamente_un_recurso(self):
        paso = PasoRuta(version=self.version, orden=1)
        with self.assertRaises(ValidationError):
            paso.full_clean()

    def test_paso_no_acepta_recursos_de_otro_roadmap(self):
        otro = Roadmap.objects.create(nombre="Otro roadmap", edicion="test")
        etapa_ajena = Etapa.objects.create(
            roadmap=otro, numero=1, titulo="Etapa externa"
        )
        paso = PasoRuta(version=self.version, orden=1, etapa=etapa_ajena)
        with self.assertRaises(ValidationError):
            paso.full_clean()

    def test_ruta_archivada_no_se_puede_publicar(self):
        ContenidoLeccion.objects.create(
            leccion=self.leccion,
            teoria_tecnica="Teoría publicada.",
            explicacion_sencilla="Explicación sencilla.",
            publicado=True,
        )
        PasoRuta.objects.create(
            version=self.version, orden=1, leccion=self.leccion
        )
        self.ruta.estado = "archivada"
        self.ruta.save()
        with self.assertRaises(ValidationError):
            publicar_version_ruta(self.version)

    def test_publicacion_exige_al_menos_un_paso_obligatorio(self):
        ContenidoLeccion.objects.create(
            leccion=self.leccion,
            teoria_tecnica="Teoría publicada.",
            explicacion_sencilla="Explicación sencilla.",
            publicado=True,
        )
        PasoRuta.objects.create(
            version=self.version, orden=1, leccion=self.leccion, obligatorio=False
        )
        with self.assertRaises(ValidationError):
            publicar_version_ruta(self.version)

    def test_publicacion_rechaza_contenido_heredado_sin_calidad_academica(self):
        ContenidoLeccion.objects.create(
            leccion=self.leccion,
            teoria_tecnica="Texto mínimo.",
            explicacion_sencilla="Texto mínimo.",
            publicado=True,
        )
        PasoRuta.objects.create(
            version=self.version, orden=1, leccion=self.leccion, obligatorio=True
        )
        with self.assertRaisesRegex(ValidationError, "estructura académica mínima"):
            publicar_version_ruta(self.version)

    def test_publicacion_exige_contenido_academico_publicado(self):
        PasoRuta.objects.create(
            version=self.version, orden=1, leccion=self.leccion, obligatorio=True
        )
        with self.assertRaises(ValidationError):
            publicar_version_ruta(self.version)
        self.version.refresh_from_db()
        self.assertEqual(self.version.estado, "borrador")

    def test_publicacion_rechaza_pasos_que_repiten_lecciones(self):
        self._crear_contenido_completo(self.leccion)
        PasoRuta.objects.create(
            version=self.version, orden=1, modulo=self.modulo, obligatorio=True
        )
        PasoRuta.objects.create(
            version=self.version, orden=2, leccion=self.leccion, obligatorio=True
        )
        with self.assertRaises(ValidationError):
            publicar_version_ruta(self.version)

    def test_version_no_puede_publicarse_fuera_del_servicio_validado(self):
        self.version.estado = "publicada"
        with self.assertRaises(ValidationError):
            self.version.save()

    def test_publicacion_exige_pasos_y_activa_version_publicada(self):
        with self.assertRaises(ValidationError):
            publicar_version_ruta(self.version)

        self._publicar_con_leccion()
        self.ruta.refresh_from_db()
        self.assertEqual(self.ruta.estado, "publicada")
        self.assertEqual(self.ruta.version_activa_id, self.version.pk)
        self.version.refresh_from_db()
        self.assertEqual(self.version.estado, "publicada")
        self.assertIsNotNone(self.version.publicada_en)

    def test_version_publicada_no_permite_editar_ni_borrar_pasos(self):
        paso, _ = self._publicar_con_leccion()
        paso.titulo_contextual = "Contenido cambiado"
        with self.assertRaises(ValidationError):
            paso.save()
        with self.assertRaises(ValidationError):
            paso.delete()

    def test_operaciones_masivas_no_eluden_inmutabilidad_de_rutas_publicadas(self):
        paso, version = self._publicar_con_leccion()

        with self.assertRaises(ValidationError):
            PasoRuta.objects.filter(pk=paso.pk).update(titulo_contextual="Alterado")
        with self.assertRaises(ValidationError):
            PasoRuta.objects.filter(pk=paso.pk).delete()
        with self.assertRaises(ValidationError):
            VersionRuta.objects.filter(pk=version.pk).update(notas_cambio="Alterado")
        with self.assertRaises(ValidationError):
            VersionRuta.objects.filter(pk=version.pk).delete()
        with self.assertRaises(ValidationError):
            RutaAprendizaje.objects.filter(pk=self.ruta.pk).update(titulo="Alterada")
        with self.assertRaises(ValidationError):
            RutaAprendizaje.objects.filter(pk=self.ruta.pk).delete()

        paso.titulo_contextual = "Cambio en lote"
        with self.assertRaises(ValidationError):
            PasoRuta.objects.bulk_update([paso], ["titulo_contextual"])
        version.notas_cambio = "Cambio en lote"
        with self.assertRaises(ValidationError):
            VersionRuta.objects.bulk_update([version], ["notas_cambio"])

    def test_operaciones_masivas_no_eluden_integridad_de_matriculas(self):
        self._publicar_con_leccion()
        inscripcion = inscribir_en_ruta(self.usuario, self.version)

        with self.assertRaises(ValidationError):
            InscripcionRuta.objects.filter(pk=inscripcion.pk).update(estado="completada")
        with self.assertRaises(ValidationError):
            InscripcionRuta.objects.filter(pk=inscripcion.pk).update(principal=True)
        with self.assertRaises(ValidationError):
            InscripcionRuta.objects.filter(pk=inscripcion.pk).delete()
        with self.assertRaises(ValidationError):
            InscripcionRuta.objects.bulk_update([inscripcion], ["principal"])

    def test_version_publicada_no_se_puede_reescribir(self):
        _, version = self._publicar_con_leccion()
        version.notas_cambio = "Alteración retroactiva"
        with self.assertRaises(ValidationError):
            version.save()

    def test_no_se_puede_eliminar_ruta_ni_version_publicada(self):
        _, version = self._publicar_con_leccion()
        with self.assertRaises(ValidationError):
            version.delete()
        with self.assertRaises(ValidationError):
            self.ruta.delete()

    def test_no_se_puede_matricular_en_version_no_publicada(self):
        with self.assertRaises(ValidationError):
            inscribir_en_ruta(self.usuario, self.version)
        self.assertEqual(InscripcionRuta.objects.count(), 0)

    def test_no_se_puede_eliminar_historial_de_matricula(self):
        self._publicar_con_leccion()
        inscripcion = inscribir_en_ruta(self.usuario, self.version)
        with self.assertRaises(ValidationError):
            inscripcion.delete()

    def test_establecer_ruta_principal_requiere_matricula_activa(self):
        self._publicar_con_leccion()
        inscripcion = inscribir_en_ruta(self.usuario, self.version)
        principal = establecer_ruta_principal(inscripcion)
        self.assertTrue(principal.principal)
        pausada = pausar_inscripcion(principal)
        with self.assertRaises(ValidationError):
            establecer_ruta_principal(pausada)

    def test_inscripcion_es_idempotente_y_cambia_ruta_principal(self):
        self._publicar_con_leccion()
        primera = inscribir_en_ruta(self.usuario, self.version, principal=True)
        repetida = inscribir_en_ruta(self.usuario, self.version, principal=True)
        self.assertEqual(primera.pk, repetida.pk)
        self.assertEqual(
            InscripcionRuta.objects.filter(
                usuario=self.usuario, version=self.version
            ).count(),
            1,
        )

        segunda_version = self._crear_ruta_publicada("backend-test", 1)
        segunda = inscribir_en_ruta(
            self.usuario, segunda_version, principal=True
        )
        primera.refresh_from_db()
        self.assertFalse(primera.principal)
        self.assertTrue(segunda.principal)
        self.assertEqual(
            InscripcionRuta.objects.filter(
                usuario=self.usuario, principal=True, estado="activa"
            ).count(),
            1,
        )

    def test_pausar_libera_ruta_principal_y_reactivar_conserva_matricula(self):
        self._publicar_con_leccion()
        inscripcion = inscribir_en_ruta(
            self.usuario, self.version, principal=True
        )
        pausada = pausar_inscripcion(inscripcion)
        self.assertEqual(pausada.estado, "pausada")
        self.assertFalse(pausada.principal)

        reactivada = inscribir_en_ruta(
            self.usuario, self.version, principal=True
        )
        self.assertEqual(reactivada.pk, inscripcion.pk)
        self.assertEqual(reactivada.estado, "activa")
        self.assertTrue(reactivada.principal)

    def test_progreso_de_ruta_se_deriva_del_progreso_canonico(self):
        self._publicar_con_leccion()
        inscripcion = inscribir_en_ruta(self.usuario, self.version)
        Progreso.objects.create(
            usuario=self.usuario,
            etapa=self.etapa,
            leccion=self.leccion,
            estado="completado",
        )
        resumen = calcular_progreso_ruta(inscripcion)
        self.assertEqual(resumen, {
            "total_pasos_obligatorios": 1,
            "pasos_completados": 1,
            "porcentaje": 100,
        })
        self.assertEqual(
            Progreso.objects.filter(usuario=self.usuario, leccion=self.leccion).count(),
            1,
        )

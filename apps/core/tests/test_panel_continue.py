from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.roadmaps.models import Etapa, Leccion, Modulo, Progreso, Roadmap

User = get_user_model()


class DashboardContinueTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='dash', password='ClaveSegura123!')
        self.user.es_propietario_local = True
        self.user.save(update_fields=['es_propietario_local'])
        self.roadmap = Roadmap.objects.create(nombre='ASCENSO', edicion='3.1', activo=True)
        self.etapa = Etapa.objects.create(roadmap=self.roadmap, numero=0, titulo='Fundamentos')
        self.modulo = Modulo.objects.create(etapa=self.etapa, numero='0.1', titulo='M0', orden=1)
        self.l1 = Leccion.objects.create(modulo=self.modulo, titulo='L1', orden=1)
        self.l2 = Leccion.objects.create(modulo=self.modulo, titulo='L2', orden=2)

    @override_settings(AUTH_DISABLED=True)
    def test_panel_muestra_continuar_leccion(self):
        resp = self.client.get(reverse('core:panel'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Continuar lección')
        self.assertContains(resp, self.l1.titulo)

    @override_settings(AUTH_DISABLED=True)
    def test_panel_salta_leccion_completada(self):
        Progreso.objects.create(usuario=self.user, etapa=self.etapa, modulo=self.modulo, leccion=self.l1, estado='completado', porcentaje=100)
        resp = self.client.get(reverse('core:panel'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, self.l2.titulo)

    @override_settings(AUTH_DISABLED=True)
    def test_panel_continuar_consultas_acotadas(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext
        # Datos representativos: varias etapas/módulos/lecciones
        for e in range(1, 6):
            etapa = Etapa.objects.create(roadmap=self.roadmap, numero=e, titulo=f"E{e}", orden=e)
            mod = Modulo.objects.create(etapa=etapa, numero=f"{e}.1", titulo=f"M{e}", orden=1)
            for i in range(1, 5):
                Leccion.objects.create(modulo=mod, titulo=f"E{e}L{i}", orden=i)
        self.client.get(reverse('core:panel'))  # warmup
        with CaptureQueriesContext(connection) as ctx:
            resp = self.client.get(reverse('core:panel'))
        self.assertEqual(resp.status_code, 200)
        # Acotado: no debe escalar cargando todas las lecciones en memoria.
        self.assertLessEqual(len(ctx), 60)

    @override_settings(AUTH_DISABLED=True)
    def test_panel_continuar_no_escala_por_leccion(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext
        # 33 etapas, 2 módulos, 5 lecciones cada una (representativo)
        for e in range(1, 34):
            etapa = Etapa.objects.create(roadmap=self.roadmap, numero=e, titulo=f"E{e}", orden=e)
            for m in range(1, 3):
                mod = Modulo.objects.create(etapa=etapa, numero=f"{e}.{m}", titulo=f"M{e}{m}", orden=m)
                for i in range(1, 6):
                    Leccion.objects.create(modulo=mod, titulo=f"E{e}M{m}L{i}", orden=i)
        self.client.get(reverse('core:panel'))  # warmup
        with CaptureQueriesContext(connection) as ctx:
            resp = self.client.get(reverse('core:panel'))
        self.assertEqual(resp.status_code, 200)
        # No debe hacer una consulta por lección/módulo (330 lecciones).
        # Límite acotado: proporcional a etapas, no a lecciones.
        # Medición observada en esta iteración: 21 consultas para 33 etapas/330 lecciones.
        self.assertLessEqual(len(ctx), 80)

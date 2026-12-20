"""Vistas del módulo core (panel principal y navegación)."""

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.accounts.identity import obtener_actor_auditoria, obtener_usuario_local, requiere_acceso, get_usuario_actual
from apps.audit.services import registrar_evento
from apps.core.models import ConfiguracionSistema
from apps.roadmaps.models import Etapa, Progreso, Roadmap
from apps.roadmaps.coverage import calcular_cobertura
from apps.roadmaps.services import (
    etapas_completadas,
    progreso_general,
    roadmap_activo,
)


def _progreso_reciente(usuario, roadmap, limite=5):
    """Devuelve actividad reciente limitada al roadmap activo.

    Si no hay roadmap activo, no muestra registros históricos de otras rutas.
    """
    if roadmap is None:
        return Progreso.objects.none()
    return (
        Progreso.objects.filter(usuario=usuario, etapa__roadmap=roadmap)
        .select_related("etapa", "leccion", "modulo")
        .order_by("-fecha_actualizacion")[:limite]
    )


def _etapa_siguiente(usuario, roadmap):
    """Devuelve la primera etapa no bloqueada y no completada, o None."""
    completadas = etapas_completadas(usuario, roadmap)
    etapas = (
        roadmap.etapas.all()
        .order_by("orden", "numero")
        .prefetch_related("prerrequisitos__etapa_requerida")
    )
    for etapa in etapas:
        if etapa.numero in completadas:
            continue
        if not etapa.esta_bloqueada_para(completadas):
            return etapa
    return None


def _continuar_aprendizaje(usuario, roadmap):
    """Devuelve la siguiente lección pendiente real (o bloqueada si no hay disponible)."""
    if roadmap is None or usuario is None:
        return None
    completadas_etapas = etapas_completadas(usuario, roadmap)
    completadas_lecciones = set(
        Progreso.objects.filter(
            usuario=usuario,
            etapa__roadmap=roadmap,
            leccion__isnull=False,
            estado="completado",
        ).values_list("leccion_id", flat=True)
    )
    etapas = list(
        roadmap.etapas.order_by("orden", "numero").prefetch_related(
            "prerrequisitos__etapa_requerida",
            "modulos__lecciones",
        )
    )
    primera_bloqueada = None
    for etapa in etapas:
        if etapa.numero in completadas_etapas:
            continue
        bloqueada = etapa.esta_bloqueada_para(completadas_etapas)
        modulos = sorted(etapa.modulos.all(), key=lambda m: (m.orden, str(m.numero)))
        for modulo in modulos:
            lecciones = sorted(modulo.lecciones.all(), key=lambda l: (l.orden, l.id))
            for leccion in lecciones:
                if leccion.id in completadas_lecciones:
                    continue
                item = {
                    "etapa": etapa,
                    "modulo": modulo,
                    "leccion": leccion,
                    "bloqueada": bloqueada,
                }
                if not bloqueada:
                    return item
                if primera_bloqueada is None:
                    primera_bloqueada = item
    return primera_bloqueada


@requiere_acceso
def panel(request):
    """Panel principal (dashboard).

    Muestra el progreso general, etapas completadas, lecciones completadas,
    próxima etapa disponible y actividad reciente. Todos los datos provienen
    de la base de datos; no se inventan porcentajes ni estadísticas.

    En modo sin autenticación no se solicitan credenciales y se usa el
    propietario local existente para asociar el progreso. La auditoría
    registra actor nulo (usuario=None).
    """
    usuario = get_usuario_actual(request)
    configuracion = ConfiguracionSistema.cargar()
    roadmap = roadmap_activo()

    avance = None
    etapas_completadas_set = set()
    lecciones_completadas = 0
    modulos_completados = 0
    proxima_etapa = None
    actividad_reciente = []
    roadmap_existe = roadmap is not None
    cobertura = calcular_cobertura(roadmap) if roadmap is not None else None

    if roadmap_existe:
        avance = progreso_general(usuario, roadmap)
        etapas_completadas_set = etapas_completadas(usuario, roadmap)

        # Lecciones y módulos completados (filtrados por el roadmap activo).
        progresos = Progreso.objects.filter(usuario=usuario, etapa__roadmap=roadmap)
        lecciones_completadas = progresos.filter(
            leccion__isnull=False, estado="completado"
        ).count()
        modulos_completados = progresos.filter(
            modulo__isnull=False, leccion__isnull=True, estado="completado"
        ).count()

        proxima_etapa = _etapa_siguiente(usuario, roadmap)

        # Próxima actividad: primera etapa no completada del roadmap.
        proxima_actividad = (
            Progreso.objects.filter(
                usuario=usuario,
                etapa__roadmap=roadmap,
                estado__in=["no_iniciado", "en_progreso"],
            )
            .select_related("etapa", "leccion", "modulo")
            .order_by("etapa__numero", "fecha_inicio")
            .first()
        )
    else:
        proxima_actividad = None

    actividad_reciente = _progreso_reciente(usuario, roadmap)
    continuar = _continuar_aprendizaje(usuario, roadmap) if roadmap_existe else None

    registrar_evento(
        "acceso_panel",
        usuario=obtener_actor_auditoria(request),
        descripcion="Acceso al panel principal.",
    )

    # Tiempo de sesión por inactividad (solo informativo en modo sin autenticación).
    sesion_timeout_minutos = (
        getattr(usuario, "sesion_timeout_minutos", None)
        or getattr(settings, "SESSION_TIMEOUT_MINUTES", 15)
    )

    return render(
        request,
        "core/panel.html",
        {
            "configuracion": configuracion,
            "continuar": continuar,
            "modulos": [
                {
                    "titulo": "Roadmap académico",
                    "descripcion": "33 etapas ASCENSO, módulos, lecciones y actividades.",
                    "url": "roadmaps:lista",
                    "icono": "🗺️",
                    "implementado": True,
                },
                {
                    "titulo": "Competencias",
                    "descripcion": "Desafíos, competencias practicadas y resultados locales.",
                    "url": "competencies:lista",
                    "icono": "🏅",
                    "implementado": True,
                },
                {
                    "titulo": "Biblioteca documental",
                    "descripcion": "Importación, búsqueda y consulta local de PDFs.",
                    "url": "library:lista",
                    "icono": "📚",
                    "implementado": True,
                },
                {
                    "titulo": "Base de conocimiento",
                    "descripcion": "Fuentes, versiones, paquetes y trazabilidad editorial.",
                    "url": "roadmaps:conocimiento",
                    "icono": "🧠",
                    "implementado": True,
                },
                {
                    "titulo": "Evaluaciones",
                    "descripcion": "Quizzes y exámenes publicados, intentos y resultados.",
                    "url": "roadmaps:evaluaciones",
                    "icono": "📝",
                    "implementado": True,
                },
                {
                    "titulo": "Evidencias",
                    "descripcion": "Portafolio local de criterios y proyectos por etapa.",
                    "url": "roadmaps:evidencias",
                    "icono": "📎",
                    "implementado": True,
                },
                {
                    "titulo": "Laboratorios",
                    "descripcion": "Lecciones y actividades de laboratorio con seguimiento local.",
                    "url": "labs:lista",
                    "icono": "🧪",
                    "implementado": True,
                },
                {
                    "titulo": "Administración y backups",
                    "descripcion": "Creación y verificación de copias locales; restauración guiada.",
                    "url": "core:backups",
                    "icono": "💾",
                    "implementado": True,
                },
                {
                    "titulo": "Vigencia y revisión",
                    "descripcion": "Estado de vigencia, revisión de fuentes y contenido publicado.",
                    "url": "vigencia:lista",
                    "icono": "📅",
                    "implementado": True,
                },
                {
                    "titulo": "Ética y seguridad del aprendizaje",
                    "descripcion": "Guías éticas, términos, privacidad local, licencia y aceptación explícita.",
                    "url": "ethics:lista",
                    "icono": "⚖️",
                    "implementado": True,
                },
            ],
            "user": usuario,
            "usuario_nombre": usuario.get_username() if usuario else "Local",
            "sesion_timeout_minutos": sesion_timeout_minutos,
            "auth_disabled": getattr(settings, "AUTH_DISABLED", False),
            "avance": avance,
            "etapas_completadas": len(etapas_completadas_set),
            "lecciones_completadas": lecciones_completadas,
            "modulos_completados": modulos_completados,
            "proxima_etapa": proxima_etapa,
            "proxima_actividad": proxima_actividad,
            "actividad_reciente": actividad_reciente,
            "roadmap_existe": roadmap_existe,
            "cobertura": cobertura,
        },
    )

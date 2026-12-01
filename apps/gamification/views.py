"""Vistas de gamificación (Fases 5-6): perfil, logros, avatar y mundo."""

from types import SimpleNamespace

from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.identity import get_usuario_actual, requiere_acceso
from apps.roadmaps.models import Etapa
from apps.roadmaps.services import etapas_completadas, roadmap_activo

from .models import ItemInventario, Logro, LogroObtenido, Mision, MisionProgreso, TransaccionMoneda, ZonaMundo
from .services import asegurar_misiones_defecto, obtener_avatar, obtener_perfil


@requiere_acceso
def perfil(request):
    """Perfil de gamificación, avatar y progreso en el mundo (local)."""
    usuario = get_usuario_actual(request)
    perfil_obj = obtener_perfil(usuario) if usuario is not None else None
    avatar = obtener_avatar(usuario) if usuario is not None else None

    logros_obtenidos = []
    logros_todos = []
    ids_obtenidos = set()
    transacciones = []
    inventario = []
    zonas_mundo = []
    completadas_nums = set()
    misiones = []

    if usuario is not None:
        asegurar_misiones_defecto()
        logros_obtenidos = list(
            LogroObtenido.objects.filter(usuario=usuario)
            .select_related("logro")
            .order_by("-obtenido_en")
        )
        ids_obtenidos = {lo.logro_id for lo in logros_obtenidos}
        logros_todos = list(Logro.objects.filter(activo=True).order_by("nombre"))
        transacciones = list(
            TransaccionMoneda.objects.filter(usuario=usuario).order_by("-creada_en")[:20]
        )
        inventario = list(
            ItemInventario.objects.filter(usuario=usuario).order_by("-obtenido_en")[:20]
        )
        misiones = list(Mision.objects.filter(activo=True).order_by("tipo", "nombre"))
        progresos_m = {
            mp.mision_id: mp
            for mp in MisionProgreso.objects.filter(usuario=usuario, mision__in=misiones)
        }
        for m in misiones:
            m.progreso_usuario = progresos_m.get(m.id)

        roadmap = roadmap_activo()
        if roadmap is not None:
            completadas_nums = etapas_completadas(usuario, roadmap)
            zonas = list(
                ZonaMundo.objects.filter(activo=True, etapa__roadmap=roadmap)
                .select_related("etapa")
                .prefetch_related("personajes_guia")
                .order_by("orden", "etapa__numero")
            )
            if zonas:
                for zona in zonas:
                    zona.completada = zona.etapa.numero in completadas_nums
                    zona.bloqueada = zona.etapa.esta_bloqueada_para(completadas_nums)
                    zona.personajes_lista = list(zona.personajes_guia.all())
                zonas_mundo = zonas
            else:
                # Vista narrativa basada en etapas reales (sin zonas configuradas)
                etapas = list(
                    roadmap.etapas.order_by("orden", "numero").prefetch_related(
                        "prerrequisitos__etapa_requerida"
                    )
                )
                zonas_mundo = [
                    SimpleNamespace(
                        nombre=f"Zona {e.numero}: {e.titulo}",
                        etapa=e,
                        completada=e.numero in completadas_nums,
                        bloqueada=e.esta_bloqueada_para(completadas_nums),
                        personajes_lista=[],
                    )
                    for e in etapas
                ]

    for logro in logros_todos:
        logro.obtenido = logro.id in ids_obtenidos

    return render(
        request,
        "gamification/perfil.html",
        {
            "perfil_gamificacion": perfil_obj,
            "avatar": avatar,
            "logros_obtenidos": logros_obtenidos[:20],
            "logros_todos": logros_todos,
            "transacciones": transacciones,
            "inventario": inventario,
            "zonas_mundo": zonas_mundo,
            "misiones": misiones,
        },
    )


@requiere_acceso
@require_POST
def guardar_avatar(request):
    """Actualiza datos cosméticos del avatar (sin ventajas académicas)."""
    usuario = get_usuario_actual(request)
    if usuario is None:
        messages.error(request, "No hay un propietario local configurado.")
        return redirect("gamification:perfil")

    avatar = obtener_avatar(usuario)
    if avatar is None:
        messages.error(request, "No se pudo obtener el avatar.")
        return redirect("gamification:perfil")

    avatar.nombre_avatar = (request.POST.get("nombre_avatar") or "").strip()[:80]
    avatar.especie = (request.POST.get("especie") or "").strip()[:60]
    avatar.clase = (request.POST.get("clase") or "").strip()[:60]
    avatar.save(update_fields=["nombre_avatar", "especie", "clase", "actualizado_en"])
    messages.success(request, "Avatar actualizado.")
    return redirect("gamification:perfil")


@requiere_acceso
def lost_kingdom(request):
    """Vista integrada del juego; mantiene la partida separada del expediente académico."""
    from .models import PartidaLostKingdom

    usuario = get_usuario_actual(request)
    estado = {}
    if usuario is not None:
        partida, _ = PartidaLostKingdom.objects.get_or_create(usuario=usuario)
        if partida.version_estado == 1 and isinstance(partida.estado, dict):
            estado = partida.estado
    return render(request, "gamification/lost_kingdom.html", {"game_state": estado})


@requiere_acceso
@require_POST
def guardar_lost_kingdom(request):
    """Guarda campos permitidos del estado de juego; nunca toca ASCENSO."""
    import json
    from django.http import JsonResponse
    from .models import PartidaLostKingdom

    usuario = get_usuario_actual(request)
    if usuario is None:
        return JsonResponse({"ok": False, "error": "No hay propietario local configurado."}, status=403)
    if len(request.body) > 8192:
        return JsonResponse({"ok": False, "error": "Estado demasiado grande."}, status=413)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"ok": False, "error": "JSON no válido."}, status=400)
    if not isinstance(payload, dict) or payload.get("version") != 1:
        return JsonResponse({"ok": False, "error": "Versión de partida no compatible."}, status=400)

    def entero(nombre, defecto, minimo, maximo):
        valor = payload.get(nombre, defecto)
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError(nombre)
        return max(minimo, min(maximo, valor))

    try:
        estado = {
            "version": 1,
            "x": entero("x", 130, 22, 1578),
            "y": entero("y", 300, 22, 878),
            "hp": entero("hp", 100, 0, 100),
            "xp": entero("xp", 0, 0, 100000),
            "level": entero("level", 1, 1, 99),
            "talkedAda": payload.get("talkedAda") is True,
            "talkedElyra": payload.get("talkedElyra") is True,
            "runes": entero("runes", 0, 0, 1),
        }
    except ValueError:
        return JsonResponse({"ok": False, "error": "Campos de partida no válidos."}, status=400)

    partida, _ = PartidaLostKingdom.objects.get_or_create(usuario=usuario)
    partida.version_estado = 1
    partida.estado = estado
    partida.save(update_fields=["version_estado", "estado", "actualizado_en"])
    return JsonResponse({"ok": True, "saved": True})

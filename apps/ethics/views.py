from __future__ import annotations

from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.identity import get_usuario_actual, requiere_acceso

from .models import AceptacionEtica

VERSION_GUIA = "1.1"


@requiere_acceso
def lista(request):
    usuario = get_usuario_actual(request)
    aceptacion = (
        AceptacionEtica.objects.filter(usuario=usuario, version_guia=VERSION_GUIA)
        .order_by("-aceptado_en")
        .first()
    )
    historial = AceptacionEtica.objects.filter(usuario=usuario).order_by("-aceptado_en")[:10]
    return render(
        request,
        "ethics/lista.html",
        {
            "aceptacion": aceptacion,
            "historial": historial,
            "version_guia": VERSION_GUIA,
        },
    )


@requiere_acceso
@require_POST
def aceptar(request):
    usuario = get_usuario_actual(request)
    if not request.POST.get("acepto"):
        messages.error(request, "Debes confirmar la aceptación explícita.")
        return redirect("ethics:lista")
    ya_aceptada = AceptacionEtica.objects.filter(
        usuario=usuario, version_guia=VERSION_GUIA
    ).exists()
    if ya_aceptada:
        messages.info(request, "La versión actual de la guía ya estaba aceptada.")
        return redirect("ethics:lista")
    AceptacionEtica.objects.create(usuario=usuario, version_guia=VERSION_GUIA)
    messages.success(request, "Aceptación ética registrada localmente.")
    return redirect("ethics:lista")

"""Vistas de catálogo y matrícula de rutas profesionales."""

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.accounts.identity import get_usuario_actual, requiere_acceso

from .learning_paths import (
    calcular_progreso_ruta,
    establecer_ruta_principal,
    inscribir_en_ruta,
    pausar_inscripcion,
)
from .models import InscripcionRuta, RutaAprendizaje


def _url_detalle(slug):
    return reverse("roadmaps:ruta_detalle", kwargs={"slug": slug})


@requiere_acceso
def ruta_detalle(request, slug):
    """Muestra rutas publicadas y el historial de rutas archivadas del estudiante."""
    ruta = get_object_or_404(
        RutaAprendizaje.objects.select_related("version_activa"),
        slug=slug,
    )
    usuario = get_usuario_actual(request)
    inscripcion = None

    if ruta.estado == "publicada":
        if (
            ruta.version_activa_id is None
            or ruta.version_activa.estado != "publicada"
        ):
            raise Http404
        if usuario is not None:
            inscripcion = (
                InscripcionRuta.objects.filter(
                    usuario=usuario,
                    version__ruta=ruta,
                    estado__in=["activa", "pausada"],
                )
                .select_related("version")
                .order_by("-actualizada_en", "-id")
                .first()
            )
            if inscripcion is None:
                inscripcion = (
                    InscripcionRuta.objects.filter(
                        usuario=usuario, version=ruta.version_activa
                    )
                    .select_related("version")
                    .first()
                )
    elif ruta.estado == "archivada":
        # Una ruta archivada no aparece como opción pública. Solo quien ya
        # tiene matrícula puede consultar su versión e historial académico.
        if usuario is None:
            raise Http404
        inscripcion = (
            InscripcionRuta.objects.filter(
                usuario=usuario,
                version__ruta=ruta,
                estado__in=["activa", "pausada"],
            )
            .select_related("version")
            .order_by("-actualizada_en", "-id")
            .first()
        )
        if inscripcion is None:
            inscripcion = (
                InscripcionRuta.objects.filter(
                    usuario=usuario, version__ruta=ruta
                )
                .select_related("version")
                .order_by("-actualizada_en", "-id")
                .first()
            )
        if inscripcion is None:
            raise Http404
    else:
        raise Http404

    version = inscripcion.version if inscripcion else ruta.version_activa
    pasos = list(
        version.pasos.select_related(
            "etapa", "modulo__etapa", "leccion__modulo__etapa"
        ).order_by("orden", "id")
    )
    progreso = (
        calcular_progreso_ruta(inscripcion)
        if inscripcion and inscripcion.estado in {"activa", "pausada"}
        else None
    )
    return render(
        request,
        "roadmaps/ruta_detalle.html",
        {
            "ruta": ruta,
            "version": version,
            "pasos": pasos,
            "inscripcion": inscripcion,
            "progreso_ruta": progreso,
            "version_desactualizada": version.pk != ruta.version_activa_id,
            "puede_matricular": usuario is not None and ruta.estado == "publicada",
        },
    )


@requiere_acceso
@require_POST
def inscribirse_ruta(request, slug):
    ruta = get_object_or_404(
        RutaAprendizaje.objects.select_related("version_activa"),
        slug=slug,
    )
    usuario = get_usuario_actual(request)
    if usuario is None:
        messages.error(
            request,
            "No hay un perfil de estudiante disponible para guardar la matrícula.",
        )
        return redirect(_url_detalle(slug))

    existente = (
        InscripcionRuta.objects.filter(
            usuario=usuario,
            version__ruta=ruta,
            estado__in=["activa", "pausada"],
        )
        .select_related("version")
        .order_by("-actualizada_en", "-id")
        .first()
    )

    if ruta.estado == "publicada" and ruta.version_activa_id and ruta.version_activa.estado == "publicada":
        version = existente.version if existente else ruta.version_activa
    elif ruta.estado == "archivada" and existente and existente.estado == "pausada":
        # Se permite reanudar una matrícula previa, nunca crear una nueva
        # matrícula ni reabrir una matrícula completada/abandonada.
        version = existente.version
    else:
        raise Http404

    try:
        inscribir_en_ruta(
            usuario,
            version,
            principal=request.POST.get("principal") == "1",
        )
    except ValidationError as exc:
        messages.error(request, "No se pudo completar la matrícula: " + "; ".join(exc.messages))
    else:
        messages.success(request, "Tu matrícula está activa. El progreso de ASCENSO se conserva.")
    return redirect(_url_detalle(slug))


@requiere_acceso
@require_POST
def pausar_ruta(request, slug):
    usuario = get_usuario_actual(request)
    if usuario is None:
        messages.error(request, "No hay un perfil de estudiante disponible.")
        return redirect(_url_detalle(slug))
    inscripcion = get_object_or_404(
        InscripcionRuta.objects.select_related("version__ruta"),
        usuario=usuario,
        version__ruta__slug=slug,
        pk=request.POST.get("inscripcion_id"),
        estado="activa",
    )
    try:
        pausar_inscripcion(inscripcion)
    except ValidationError as exc:
        messages.error(request, "No se pudo pausar la ruta: " + "; ".join(exc.messages))
    else:
        messages.success(request, "Ruta pausada. Tu progreso se conserva.")
    return redirect(_url_detalle(slug))


@requiere_acceso
@require_POST
def hacer_ruta_principal(request, slug):
    usuario = get_usuario_actual(request)
    if usuario is None:
        messages.error(request, "No hay un perfil de estudiante disponible.")
        return redirect(_url_detalle(slug))
    inscripcion = get_object_or_404(
        InscripcionRuta.objects.select_related("version__ruta"),
        usuario=usuario,
        version__ruta__slug=slug,
        pk=request.POST.get("inscripcion_id"),
        estado="activa",
    )
    try:
        establecer_ruta_principal(inscripcion)
    except ValidationError as exc:
        messages.error(request, "No se pudo cambiar la ruta principal: " + "; ".join(exc.messages))
    else:
        messages.success(request, "Esta es ahora tu ruta principal.")
    return redirect(_url_detalle(slug))

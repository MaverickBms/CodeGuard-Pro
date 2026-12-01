from __future__ import annotations

from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render
from django.utils import timezone

from apps.accounts.identity import requiere_acceso
from apps.roadmaps.models import ContenidoLeccionActivo, FuenteConocimiento, VersionContenidoLeccion

ESTADOS_LICENCIA = dict(FuenteConocimiento.ESTADOS_LICENCIA)


@requiere_acceso
def lista(request):
    q = (request.GET.get("q") or "").strip()[:120]
    estado = (request.GET.get("estado") or "").strip()
    activa = (request.GET.get("activa") or "").strip()

    fuentes = FuenteConocimiento.objects.all().order_by(
        "estado_revision_licencia", "publicador", "titulo"
    )
    if q:
        fuentes = fuentes.filter(
            Q(publicador__icontains=q)
            | Q(titulo__icontains=q)
            | Q(url_canonica__icontains=q)
            | Q(identificador_licencia__icontains=q)
        )
    if estado in ESTADOS_LICENCIA:
        fuentes = fuentes.filter(estado_revision_licencia=estado)
    if activa == "1":
        fuentes = fuentes.filter(activa=True)
    elif activa == "0":
        fuentes = fuentes.filter(activa=False)

    all_fuentes = FuenteConocimiento.objects.all()
    total_fuentes = all_fuentes.count()
    fuentes_pendientes = all_fuentes.filter(estado_revision_licencia="pendiente").count()
    fuentes_compatibles = all_fuentes.filter(estado_revision_licencia="compatible").count()
    fuentes_solo_ref = all_fuentes.filter(estado_revision_licencia="solo_referencia").count()
    fuentes_requieren = all_fuentes.filter(estado_revision_licencia="requiere_permiso").count()
    fuentes_no_reutil = all_fuentes.filter(estado_revision_licencia="no_reutilizable").count()
    fuentes_sin_revision = all_fuentes.filter(revisada_en__isnull=True).count()
    fuentes_inactivas = all_fuentes.filter(activa=False).count()

    publicadas = VersionContenidoLeccion.objects.filter(estado="publicada").count()
    activas = ContenidoLeccionActivo.objects.count()
    borradores = VersionContenidoLeccion.objects.filter(estado="borrador").count()
    en_revision = VersionContenidoLeccion.objects.filter(estado="revision").count()
    retiradas = VersionContenidoLeccion.objects.filter(estado="retirada").count()
    ultima_publicacion = (
        VersionContenidoLeccion.objects.filter(estado="publicada", publicada_en__isnull=False)
        .order_by("-publicada_en")
        .values_list("publicada_en", flat=True)
        .first()
    )

    atencion = []
    if fuentes_pendientes:
        atencion.append(f"{fuentes_pendientes} fuente(s) con licencia pendiente de revisión.")
    if fuentes_requieren:
        atencion.append(f"{fuentes_requieren} fuente(s) requieren permiso antes de reutilizar.")
    if fuentes_no_reutil:
        atencion.append(f"{fuentes_no_reutil} fuente(s) marcadas como no reutilizables.")
    if fuentes_sin_revision:
        atencion.append(f"{fuentes_sin_revision} fuente(s) sin fecha de revisión registrada.")
    if not atencion:
        atencion.append("No hay alertas de vigencia pendientes en las fuentes registradas.")

    paginator = Paginator(fuentes, 20)
    pagina = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "vigencia/lista.html",
        {
            "pagina": pagina,
            "fuentes": pagina.object_list,
            "q": q,
            "estado": estado,
            "activa_filtro": activa,
            "estados_licencia": FuenteConocimiento.ESTADOS_LICENCIA,
            "total_fuentes": total_fuentes,
            "fuentes_pendientes": fuentes_pendientes,
            "fuentes_compatibles": fuentes_compatibles,
            "fuentes_solo_ref": fuentes_solo_ref,
            "fuentes_requieren": fuentes_requieren,
            "fuentes_no_reutil": fuentes_no_reutil,
            "fuentes_sin_revision": fuentes_sin_revision,
            "fuentes_inactivas": fuentes_inactivas,
            "publicadas": publicadas,
            "activas": activas,
            "borradores": borradores,
            "en_revision": en_revision,
            "retiradas": retiradas,
            "ultima_publicacion": ultima_publicacion,
            "atencion": atencion,
            "ahora": timezone.now(),
        },
    )

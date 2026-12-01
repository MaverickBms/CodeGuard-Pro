from __future__ import annotations

from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.identity import get_usuario_actual, requiere_acceso
from apps.roadmaps.models import Leccion, Progreso


@requiere_acceso
def lista(request):
    usuario = get_usuario_actual(request)
    q = (request.GET.get("q") or "").strip()[:120]
    etapa = (request.GET.get("etapa") or "").strip()
    base_q = Q(tipo="laboratorio") | Q(titulo__icontains="laboratorio") | Q(descripcion__icontains="laboratorio") | Q(modulo__etapa__numero=22)
    qs = (
        Leccion.objects.filter(base_q)
        .select_related("modulo__etapa")
        .order_by("modulo__etapa__numero", "modulo__orden", "orden", "id")
        .distinct()
    )
    if q:
        qs = qs.filter(Q(titulo__icontains=q) | Q(descripcion__icontains=q) | Q(modulo__titulo__icontains=q))
    if etapa.isdigit():
        qs = qs.filter(modulo__etapa__numero=int(etapa))
    lecciones = list(qs)
    progreso_map = {}
    if lecciones:
        ids = [l.id for l in lecciones]
        for p in Progreso.objects.filter(usuario=usuario, leccion_id__in=ids):
            progreso_map[p.leccion_id] = p.estado
    for l in lecciones:
        l.estado_usuario = progreso_map.get(l.id, "no_iniciado")
    paginator = Paginator(lecciones, 30)
    pagina = paginator.get_page(request.GET.get("page"))
    etapas = (
        Leccion.objects.filter(base_q)
        .values_list("modulo__etapa__numero", "modulo__etapa__titulo")
        .distinct().order_by("modulo__etapa__numero")
    )
    return render(request, "labs/lista.html", {
        "pagina": pagina, "lecciones": pagina.object_list,
        "q": q, "etapa_filtro": etapa,
        "etapas": [(n, t) for n, t in etapas],
        "total": paginator.count,
    })


@requiere_acceso
def detalle(request, pk):
    usuario = get_usuario_actual(request)
    base_q = Q(tipo="laboratorio") | Q(titulo__icontains="laboratorio") | Q(descripcion__icontains="laboratorio") | Q(modulo__etapa__numero=22)
    leccion = get_object_or_404(
        Leccion.objects.select_related("modulo__etapa").filter(base_q).distinct(),
        pk=pk,
    )
    progreso = Progreso.objects.filter(usuario=usuario, leccion=leccion).first()
    return render(request, "labs/detalle.html", {
        "leccion": leccion,
        "progreso": progreso,
    })

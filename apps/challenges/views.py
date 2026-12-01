from __future__ import annotations

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.identity import get_usuario_actual, requiere_acceso

from .models import Desafio, ResultadoDesafio
from .services import registrar_resultado_desafio


TIPOS = dict(Desafio.TIPOS)
DIFICULTADES = dict(Desafio.DIFICULTADES)


@requiere_acceso
def lista(request):
    usuario = get_usuario_actual(request)
    q = (request.GET.get("q") or "").strip()[:120]
    tipo = (request.GET.get("tipo") or "").strip()
    dificultad = (request.GET.get("dificultad") or "").strip()
    qs = Desafio.objects.filter(activo=True).select_related("etapa", "modulo")
    if q:
        qs = qs.filter(Q(nombre__icontains=q) | Q(competencia__icontains=q) | Q(descripcion__icontains=q))
    if tipo in TIPOS:
        qs = qs.filter(tipo=tipo)
    if dificultad in DIFICULTADES:
        qs = qs.filter(dificultad=dificultad)
    qs = qs.annotate(
        intentos=Count("resultados", filter=Q(resultados__usuario=usuario)),
        completados=Count("resultados", filter=Q(resultados__usuario=usuario, resultados__completado=True)),
        promedio=Avg("resultados__puntuacion", filter=Q(resultados__usuario=usuario)),
    ).order_by("tipo", "nombre")
    paginator = Paginator(qs, 20)
    pagina = paginator.get_page(request.GET.get("page"))
    return render(request, "competencies/lista.html", {
        "pagina": pagina,
        "desafios": pagina.object_list,
        "q": q,
        "tipo": tipo,
        "dificultad": dificultad,
        "tipos": Desafio.TIPOS,
        "dificultades": Desafio.DIFICULTADES,
        "total": paginator.count,
    })


@requiere_acceso
def detalle(request, pk):
    usuario = get_usuario_actual(request)
    desafio = get_object_or_404(Desafio.objects.select_related("etapa", "modulo"), pk=pk, activo=True)
    resultados = ResultadoDesafio.objects.filter(desafio=desafio, usuario=usuario).order_by("-creado_en")[:20]
    stats = ResultadoDesafio.objects.filter(desafio=desafio, usuario=usuario).aggregate(
        intentos=Count("id"),
        completados=Count("id", filter=Q(completado=True)),
        promedio=Avg("puntuacion"),
    )
    return render(request, "competencies/detalle.html", {
        "desafio": desafio,
        "resultados": resultados,
        "stats": stats,
    })


@requiere_acceso
def crear(request):
    usuario = get_usuario_actual(request)
    if not usuario.is_staff:
        messages.error(request, "Se requieren permisos editoriales locales.")
        return redirect("competencies:lista")
    from apps.roadmaps.models import Etapa, Modulo
    if request.method == "POST":
        nombre = (request.POST.get("nombre") or "").strip()[:160]
        tipo = (request.POST.get("tipo") or "minijuego").strip()
        competencia = (request.POST.get("competencia") or "").strip()[:200]
        dificultad = (request.POST.get("dificultad") or "basica").strip()
        descripcion = (request.POST.get("descripcion") or "").strip()
        etapa_id = (request.POST.get("etapa") or "").strip()
        modulo_id = (request.POST.get("modulo") or "").strip()
        if not nombre or not competencia:
            messages.error(request, "Nombre y competencia son obligatorios.")
        elif tipo not in TIPOS or dificultad not in DIFICULTADES:
            messages.error(request, "Tipo o dificultad no válidos.")
        else:
            etapa = Etapa.objects.filter(pk=etapa_id).first() if etapa_id.isdigit() else None
            modulo = Modulo.objects.filter(pk=modulo_id).first() if modulo_id.isdigit() else None
            Desafio.objects.create(
                nombre=nombre, tipo=tipo, competencia=competencia,
                dificultad=dificultad, descripcion=descripcion,
                etapa=etapa, modulo=modulo, activo=True,
            )
            messages.success(request, "Desafío creado.")
            return redirect("competencies:lista")
    etapas = Etapa.objects.order_by("numero")
    modulos = Modulo.objects.select_related("etapa").order_by("etapa__numero", "orden")
    return render(request, "competencies/form.html", {
        "etapas": etapas, "modulos": modulos,
        "tipos": Desafio.TIPOS, "dificultades": Desafio.DIFICULTADES,
    })


@requiere_acceso
@require_POST
def registrar_resultado(request, pk):
    usuario = get_usuario_actual(request)
    desafio = get_object_or_404(Desafio, pk=pk, activo=True)
    puntuacion_raw = (request.POST.get("puntuacion") or "").strip()
    completado = request.POST.get("completado") == "on"
    tiempo_raw = (request.POST.get("tiempo_segundos") or "").strip()
    retro = (request.POST.get("retroalimentacion") or "").strip()[:1000]
    try:
        puntuacion = int(puntuacion_raw) if puntuacion_raw != "" else None
        if puntuacion is not None and not (0 <= puntuacion <= 100):
            raise ValueError()
        tiempo = int(tiempo_raw) if tiempo_raw != "" else None
        if tiempo is not None and tiempo < 0:
            raise ValueError()
    except ValueError:
        messages.error(request, "Puntuación (0-100) o tiempo no válidos.")
        return redirect("competencies:detalle", pk=pk)
    try:
        registrar_resultado_desafio(
            usuario, desafio, puntuacion=puntuacion, completado=completado,
            tiempo_segundos=tiempo, retroalimentacion=retro,
        )
    except Exception as exc:
        messages.error(request, f"No se pudo registrar el resultado: {exc}")
        return redirect("competencies:detalle", pk=pk)
    messages.success(request, "Resultado registrado.")
    return redirect("competencies:detalle", pk=pk)

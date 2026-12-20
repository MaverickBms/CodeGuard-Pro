"""Administración del módulo académico."""

from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from .learning_paths import publicar_version_ruta
from .models import (
    Actividad,
    CriterioFinalizacion,
    ContenidoLeccion,
    EjemploLeccion,
    EjercicioLeccion,
    Etapa,
    InscripcionRuta,
    Leccion,
    Modulo,
    PasoRuta,
    Prerrequisito,
    Progreso,
    RutaAprendizaje,
    RecursoAudiovisual,
    Roadmap,
    VersionRuta,
)


class ModuloInline(admin.TabularInline):
    model = Modulo
    extra = 0
    fields = ("numero", "titulo", "orden")


@admin.register(Roadmap)
class RoadmapAdmin(admin.ModelAdmin):
    list_display = ("nombre", "edicion", "activo", "fecha_consolidacion")
    list_filter = ("activo", "edicion")
    search_fields = ("nombre", "fuente")


@admin.register(Etapa)
class EtapaAdmin(admin.ModelAdmin):
    list_display = ("numero", "titulo", "prioridad", "desarrollada_en_mvp", "roadmap")
    list_filter = ("prioridad", "desarrollada_en_mvp", "bloque", "roadmap")
    search_fields = ("titulo", "objetivo", "proyecto")
    ordering = ("roadmap", "numero")
    inlines = [ModuloInline]


@admin.register(Modulo)
class ModuloAdmin(admin.ModelAdmin):
    list_display = ("numero", "titulo", "etapa")
    list_filter = ("etapa__roadmap", "etapa__prioridad")
    search_fields = ("titulo", "numero")


@admin.register(Leccion)
class LeccionAdmin(admin.ModelAdmin):
    list_display = ("titulo", "modulo", "tipo", "orden")
    list_filter = ("tipo", "modulo__etapa__roadmap")
    search_fields = ("titulo", "descripcion")


@admin.register(Actividad)
class ActividadAdmin(admin.ModelAdmin):
    list_display = ("titulo", "leccion", "tipo", "obligatoria")
    list_filter = ("tipo", "obligatoria")


@admin.register(Prerrequisito)
class PrerrequisitoAdmin(admin.ModelAdmin):
    list_display = ("etapa", "etapa_requerida", "documentado")
    list_filter = ("documentado",)
    search_fields = ("etapa__titulo", "etapa_requerida__titulo")


@admin.register(CriterioFinalizacion)
class CriterioFinalizacionAdmin(admin.ModelAdmin):
    list_display = ("etapa", "titulo", "tipo", "obligatorio")
    list_filter = ("tipo", "obligatorio")


@admin.register(Progreso)
class ProgresoAdmin(admin.ModelAdmin):
    list_display = ("usuario", "etapa", "estado", "porcentaje", "fecha_actualizacion")
    list_filter = ("estado", "etapa__roadmap")
    search_fields = ("usuario__username", "etapa__titulo")

class EjemploLeccionInline(admin.TabularInline):
    model = EjemploLeccion
    extra = 0


class EjercicioLeccionInline(admin.StackedInline):
    model = EjercicioLeccion
    extra = 0
    fields = (
        "titulo", "enunciado", "instrucciones", "lenguaje", "nivel",
        "codigo_inicial", "pista_1", "pista_2", "pista_3",
        "obligatorio", "orden", "publicado",
    )


@admin.register(ContenidoLeccion)
class ContenidoLeccionAdmin(admin.ModelAdmin):
    list_display = ("leccion", "publicado", "actualizado_en")
    list_filter = ("publicado", "leccion__modulo__etapa__roadmap")
    search_fields = ("leccion__titulo", "teoria_tecnica", "explicacion_sencilla")
    fieldsets = (
        ("Lección", {"fields": ("leccion", "publicado")}),
        ("Aprendizaje", {"fields": (
            "objetivos_aprendizaje", "conocimientos_previos", "introduccion",
            "teoria_tecnica", "explicacion_sencilla", "conceptos_fundamentales",
            "aplicaciones_practicas", "errores_frecuentes",
            "evaluacion_aprendizaje", "bibliografia_complementaria",
            "nivel_dificultad", "notas",
        )}),
    )


@admin.register(RecursoAudiovisual)
class RecursoAudiovisualAdmin(admin.ModelAdmin):
    list_display = ("titulo", "canal", "leccion", "estado_revision", "disponible", "duracion_segundos")
    list_filter = ("estado_revision", "idioma", "subtitulos", "disponible")
    search_fields = ("titulo", "canal", "leccion__titulo")
    readonly_fields = ("video_id", "creado_en", "actualizado_en")


@admin.register(EjemploLeccion)
class EjemploLeccionAdmin(admin.ModelAdmin):
    list_display = ("titulo", "leccion", "lenguaje", "orden", "publicado")
    list_filter = ("lenguaje", "publicado")
    search_fields = ("titulo", "leccion__titulo", "explicacion")


@admin.register(EjercicioLeccion)
class EjercicioLeccionAdmin(admin.ModelAdmin):
    list_display = ("titulo", "leccion", "nivel", "obligatorio", "publicado")
    list_filter = ("nivel", "obligatorio", "publicado")
    search_fields = ("titulo", "enunciado", "leccion__titulo")
    fields = (
        "leccion", "titulo", "enunciado", "instrucciones", "lenguaje", "nivel",
        "codigo_inicial", "pista_1", "pista_2", "pista_3",
        "obligatorio", "orden", "publicado",
    )



class PasoRutaInline(admin.TabularInline):
    model = PasoRuta
    extra = 0
    fields = ("orden", "etapa", "modulo", "leccion", "titulo_contextual", "obligatorio")

    def has_add_permission(self, request, obj=None):
        return super().has_add_permission(request, obj) and (
            obj is None or obj.estado != "publicada"
        )

    def has_delete_permission(self, request, obj=None):
        return super().has_delete_permission(request, obj) and (
            obj is None or obj.estado != "publicada"
        )

    def get_readonly_fields(self, request, obj=None):
        if obj is not None and obj.estado == "publicada":
            return ("orden", "etapa", "modulo", "leccion", "titulo_contextual", "obligatorio")
        return ()


@admin.register(RutaAprendizaje)
class RutaAprendizajeAdmin(admin.ModelAdmin):
    list_display = ("titulo", "tipo", "estado", "nivel", "version_activa")
    list_filter = ("tipo", "estado", "nivel")
    search_fields = ("titulo", "slug", "objetivo")

    def has_delete_permission(self, request, obj=None):
        return super().has_delete_permission(request, obj) and (
            obj is None or obj.estado != "publicada"
        )


@admin.register(VersionRuta)
class VersionRutaAdmin(admin.ModelAdmin):
    list_display = ("ruta", "numero", "estado", "publicada_en")
    list_filter = ("estado",)
    search_fields = ("ruta__titulo", "ruta__slug")
    inlines = (PasoRutaInline,)

    actions = ("publicar_versiones_seleccionadas",)

    @admin.action(description="Publicar versiones seleccionadas (comprobar contenido publicado)")
    def publicar_versiones_seleccionadas(self, request, queryset):
        rutas_procesadas = set()
        publicadas = 0
        errores = []
        for version in queryset.select_related("ruta").order_by("ruta_id", "numero"):
            if version.ruta_id in rutas_procesadas:
                errores.append(
                    f"{version.ruta}: seleccionaste más de una versión; publica una por vez."
                )
                continue
            rutas_procesadas.add(version.ruta_id)
            try:
                publicar_version_ruta(version)
            except ValidationError as exc:
                errores.append(f"{version}: {'; '.join(exc.messages)}")
            else:
                publicadas += 1
        if publicadas:
            self.message_user(
                request,
                f"Se publicaron {publicadas} versión(es) de ruta.",
                level=messages.SUCCESS,
            )
        if errores:
            self.message_user(
                request,
                "No se publicaron algunas versiones: " + " | ".join(errores),
                level=messages.ERROR,
            )

    def get_readonly_fields(self, request, obj=None):
        if obj is not None and obj.estado == "publicada":
            return ("ruta", "numero", "estado", "notas_cambio", "creada_en", "publicada_en")
        return ()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(InscripcionRuta)
class InscripcionRutaAdmin(admin.ModelAdmin):
    list_display = ("usuario", "version", "estado", "principal", "inscrita_en")
    list_filter = ("estado", "principal")
    search_fields = ("usuario__username", "version__ruta__titulo", "version__ruta__slug")
    readonly_fields = (
        "usuario", "version", "estado", "principal",
        "inscrita_en", "actualizada_en", "completada_en",
    )

    def has_delete_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False

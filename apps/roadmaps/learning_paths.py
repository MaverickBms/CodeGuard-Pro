"""Servicios transaccionales para publicar rutas y gestionar matrículas.

El progreso de una ruta se deriva de apps.roadmaps.models.Progreso. Este módulo
no crea ni modifica registros de progreso académico ni concede recompensas.
"""

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .models import (
    EstadoSincronizacion,
    InscripcionRuta,
    Leccion,
    PasoRuta,
    Progreso,
    RutaAprendizaje,
    VersionRuta,
)



def _validar_contenido_publicado(pasos):
    """Impide publicar pasos cuyo contenido académico no está disponible."""
    canal = getattr(settings, "CODEGUARD_KNOWLEDGE_CHANNEL", "stable")
    paquetes_activos = EstadoSincronizacion.objects.filter(
        channel=canal, active_package__estado="activo"
    ).values_list("active_package_id", flat=True)
    publicadas = Leccion.objects.filter(
        Q(
            contenido__publicado=True,
            contenido__teoria_tecnica__gt="",
            contenido__explicacion_sencilla__gt="",
        )
        | Q(contenido_activo__version__estado="publicada")
        | Q(contenidos_paquete__paquete_id__in=paquetes_activos)
    ).distinct()

    lecciones_ya_incluidas = set()
    for paso in pasos:
        if paso.leccion_id:
            ids_requeridos = {paso.leccion_id}
        elif paso.modulo_id:
            ids_requeridos = set(
                Leccion.objects.filter(modulo_id=paso.modulo_id).values_list("pk", flat=True)
            )
        else:
            ids_requeridos = set(
                Leccion.objects.filter(modulo__etapa_id=paso.etapa_id).values_list(
                    "pk", flat=True
                )
            )
        if not ids_requeridos:
            raise ValidationError(
                f"El paso {paso.orden} no contiene lecciones que se puedan estudiar."
            )
        solapadas = lecciones_ya_incluidas.intersection(ids_requeridos)
        if solapadas:
            raise ValidationError(
                f"El paso {paso.orden} repite lecciones ya incluidas en otro paso."
            )
        lecciones_ya_incluidas.update(ids_requeridos)
        disponibles = set(
            publicadas.filter(pk__in=ids_requeridos).values_list("pk", flat=True)
        )
        faltantes = len(ids_requeridos - disponibles)
        if faltantes:
            raise ValidationError(
                f"El paso {paso.orden} contiene {faltantes} lección(es) sin contenido publicado."
            )


@transaction.atomic
def publicar_version_ruta(version):
    """Publica una versión validada y la establece como versión activa de su ruta."""
    version = (
        VersionRuta.objects.select_for_update()
        .select_related("ruta")
        .get(pk=getattr(version, "pk", version))
    )
    ruta = RutaAprendizaje.objects.select_for_update().get(pk=version.ruta_id)

    if version.estado != "borrador":
        raise ValidationError("Solo se puede publicar una versión que esté en borrador.")
    if ruta.estado == "archivada":
        raise ValidationError("No se puede publicar una ruta archivada.")

    pasos = list(version.pasos.select_related(
        "etapa__roadmap",
        "modulo__etapa__roadmap",
        "leccion__modulo__etapa__roadmap",
    ))
    if not pasos:
        raise ValidationError("No se puede publicar una ruta sin pasos curriculares.")
    if not any(paso.obligatorio for paso in pasos):
        raise ValidationError("Una ruta publicada necesita al menos un paso obligatorio.")

    for paso in pasos:
        paso.full_clean()
    _validar_contenido_publicado(pasos)

    version.estado = "publicada"
    version.publicada_en = timezone.now()
    version._publicacion_validada = True
    version.save(update_fields=["estado", "publicada_en"])

    ruta.estado = "publicada"
    ruta.version_activa = version
    ruta._publicacion_validada = True
    ruta.full_clean()
    ruta.save(update_fields=["estado", "version_activa", "actualizado_en"])
    return version


@transaction.atomic
def inscribir_en_ruta(usuario, version, *, principal=False):
    """Crea o reactiva una matrícula sin duplicar el progreso académico."""
    usuario_model = get_user_model()
    usuario_model.objects.select_for_update().get(pk=usuario.pk)
    version = (
        VersionRuta.objects.select_for_update()
        .select_related("ruta")
        .get(pk=getattr(version, "pk", version))
    )
    if version.estado != "publicada":
        raise ValidationError("La versión de ruta no está publicada.")

    inscripcion = (
        InscripcionRuta.objects.select_for_update()
        .filter(usuario=usuario, version=version)
        .first()
    )
    if inscripcion is None:
        if version.ruta.estado != "publicada" or version.ruta.version_activa_id != version.pk:
            raise ValidationError("La ruta no está disponible para nuevas matrículas.")
        inscripcion = InscripcionRuta.objects.create(
            usuario=usuario,
            version=version,
            estado="activa",
            principal=False,
        )
    elif inscripcion.estado == "pausada":
        inscripcion.estado = "activa"
        inscripcion.save(update_fields=["estado", "actualizada_en"])
    elif inscripcion.estado != "activa":
        raise ValidationError(
            "La matrícula ya está cerrada. No se reactiva una ruta completada o abandonada."
        )

    if principal:
        InscripcionRuta.objects.select_for_update().filter(
            usuario=usuario, principal=True, estado="activa"
        ).exclude(pk=inscripcion.pk).update(
            principal=False, actualizada_en=timezone.now()
        )
        if not inscripcion.principal:
            inscripcion.principal = True
            inscripcion.save(update_fields=["principal", "actualizada_en"])
    return inscripcion


@transaction.atomic
def establecer_ruta_principal(inscripcion):
    """Selecciona una matrícula activa como ruta principal del estudiante."""
    usuario_model = get_user_model()
    usuario_model.objects.select_for_update().get(pk=inscripcion.usuario_id)
    inscripcion = (
        InscripcionRuta.objects.select_for_update()
        .select_related("version__ruta")
        .get(pk=inscripcion.pk)
    )
    if inscripcion.estado != "activa":
        raise ValidationError("Solo una matrícula activa puede ser la ruta principal.")
    InscripcionRuta.objects.filter(
        usuario_id=inscripcion.usuario_id, principal=True, estado="activa"
    ).exclude(pk=inscripcion.pk).update(
        principal=False, actualizada_en=timezone.now()
    )
    if not inscripcion.principal:
        inscripcion.principal = True
        inscripcion.save(update_fields=["principal", "actualizada_en"])
    return inscripcion


@transaction.atomic
def pausar_inscripcion(inscripcion):
    """Pausa una matrícula y libera la selección de ruta principal."""
    usuario_model = get_user_model()
    usuario_model.objects.select_for_update().get(pk=inscripcion.usuario_id)
    inscripcion = InscripcionRuta.objects.select_for_update().get(pk=inscripcion.pk)
    if inscripcion.estado != "activa":
        raise ValidationError("Solo se puede pausar una matrícula activa.")
    inscripcion.estado = "pausada"
    inscripcion.principal = False
    inscripcion.save(update_fields=["estado", "principal", "actualizada_en"])
    return inscripcion



def _paso_completado(usuario_id, paso):
    consulta = Progreso.objects.filter(usuario_id=usuario_id, estado="completado")
    if paso.etapa_id:
        consulta = consulta.filter(
            etapa_id=paso.etapa_id,
            modulo__isnull=True,
            leccion__isnull=True,
            actividad__isnull=True,
        )
    elif paso.modulo_id:
        consulta = consulta.filter(
            etapa_id=paso.modulo.etapa_id,
            modulo_id=paso.modulo_id,
            leccion__isnull=True,
            actividad__isnull=True,
        )
    else:
        consulta = consulta.filter(
            etapa_id=paso.leccion.modulo.etapa_id,
            leccion_id=paso.leccion_id,
            actividad__isnull=True,
        )
    return consulta.exists()


def calcular_progreso_ruta(inscripcion):
    """Calcula el avance sobre pasos obligatorios usando el progreso canónico."""
    inscripcion = (
        InscripcionRuta.objects.select_related("version")
        .get(pk=inscripcion.pk)
    )
    pasos = list(
        PasoRuta.objects.filter(version=inscripcion.version, obligatorio=True)
        .select_related("etapa", "modulo", "leccion__modulo")
        .order_by("orden", "id")
    )
    total = len(pasos)
    completados = sum(
        1 for paso in pasos if _paso_completado(inscripcion.usuario_id, paso)
    )
    porcentaje = round(completados * 100 / total) if total else 0
    return {
        "total_pasos_obligatorios": total,
        "pasos_completados": completados,
        "porcentaje": porcentaje,
    }

"""Servicios transaccionales para publicar rutas y gestionar matrículas.

El progreso de una ruta se deriva de apps.roadmaps.models.Progreso. Este módulo
no crea ni modifica registros de progreso académico ni concede recompensas.
"""

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .knowledge import (
    validar_contenido_legado_para_ruta,
    validar_version_publicada_para_ruta,
    validar_snapshot_academico,
)
from .models import (
    InscripcionRuta,
    Leccion,
    PasoRuta,
    Progreso,
    RutaAprendizaje,
    VersionRuta,
)
from .services import obtener_contenido_activo



def _validar_leccion_para_ruta(leccion):
    """Exige una versión académica completa, no solo texto mínimamente visible."""
    activo = obtener_contenido_activo(leccion)

    if activo["origen"] == "editorial":
        version = activo["version"]
        if version is None:
            raise ValidationError("No existe una versión editorial publicada.")
        validar_version_publicada_para_ruta(version)
        return

    if activo["origen"] == "paquete":
        paquete = activo["paquete"]
        if paquete is None or paquete.estado != "activo":
            raise ValidationError("El paquete de conocimiento no está activo.")
        if not paquete.fuentes_catalogo.exists():
            raise ValidationError("El paquete no conserva fuentes documentadas para el contenido.")
        documento = leccion.contenidos_paquete.filter(
            paquete=paquete
        ).values_list("documento", flat=True).first()
        if not isinstance(documento, dict):
            raise ValidationError("El paquete no contiene un snapshot válido para esta lección.")
        referencias = documento.get("fuentes")
        if not isinstance(referencias, list) or not referencias:
            raise ValidationError("El snapshot offline no documenta fuentes para esta lección.")
        fuentes_documento = {
            str(item.get("clave"))
            for item in referencias
            if isinstance(item, dict) and item.get("clave")
        }
        fuentes_paquete = {
            str(clave)
            for clave in paquete.fuentes_catalogo.values_list("source_uuid", flat=True)
        }
        if not fuentes_documento or not fuentes_documento.issubset(fuentes_paquete):
            raise ValidationError("Las fuentes del snapshot no coinciden con el catálogo firmado del paquete.")
        validar_snapshot_academico(
            documento.get("snapshot"), exigir_esquema_v2=True
        )
        return

    contenido = activo["contenido"]
    if contenido is None:
        raise ValidationError("La lección no tiene contenido publicado disponible.")
    validar_contenido_legado_para_ruta(leccion, contenido)


def _validar_contenido_publicado(pasos):
    """Valida disponibilidad y calidad académica de cada lección incluida."""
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

    lecciones = list(
        Leccion.objects.filter(pk__in=lecciones_ya_incluidas)
        .select_related("contenido", "modulo__etapa")
        .order_by("modulo__etapa__numero", "modulo__numero", "orden", "id")
    )
    if len(lecciones) != len(lecciones_ya_incluidas):
        raise ValidationError("Uno o más recursos de la ruta ya no existen.")

    for leccion in lecciones:
        try:
            _validar_leccion_para_ruta(leccion)
        except ValidationError as exc:
            detalle = "; ".join(exc.messages)
            raise ValidationError(
                f"La lección «{leccion.titulo}» no supera la puerta editorial: {detalle}"
            ) from exc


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

"""Modelos del módulo académico: Roadmap ASCENSO.

La jerarquía reproduce los requisitos RD-004 (roadmap, etapa, módulo, lección,
actividad), RD-005 (prerrequisitos) y RD-006 (criterios de finalización).
El contenido de las 33 etapas se carga desde el documento maestro oficial
ASCENSO 3.1; este módulo no inventa etapas ni dependencias.
"""

import hashlib
import json
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models, transaction
from django.utils import timezone


class Roadmap(models.Model):
    """Contenedor raíz de una ruta formativa (ASCENSO 3.1 u otra futura)."""

    nombre = models.CharField(max_length=200, verbose_name="nombre")
    edicion = models.CharField(max_length=20, verbose_name="edición")
    fecha_consolidacion = models.DateField(
        null=True, blank=True, verbose_name="fecha de consolidación"
    )
    fuente = models.CharField(max_length=255, blank=True, verbose_name="fuente documental")
    sha256_fuente = models.CharField(
        max_length=64, blank=True, verbose_name="SHA-256 de la fuente"
    )
    activo = models.BooleanField(default=True, verbose_name="activo")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "roadmap"
        verbose_name_plural = "roadmaps"
        ordering = ["-activo", "-actualizado_en"]
        constraints = [
            models.UniqueConstraint(
                fields=["nombre", "edicion"], name="roadmap_unico_nombre_edicion"
            )
        ]

    def __str__(self) -> str:
        return f"{self.nombre} ({self.edicion})"

    @property
    def total_etapas(self) -> int:
        return self.etapas.count()

    @property
    def total_modulos(self) -> int:
        return Modulo.objects.filter(etapa__roadmap=self).count()

    @property
    def total_lecciones(self) -> int:
        return Leccion.objects.filter(modulo__etapa__roadmap=self).count()

    @property
    def total_proyectos(self) -> int:
        return self.etapas.exclude(proyecto="").count()


class Etapa(models.Model):
    """Etapa numerada del roadmap (0 a 32 en ASCENSO 3.1)."""

    PRIORIDADES = [
        ("P1", "P1 — Obligatoria"),
        ("P2", "P2 — Complementaria"),
        ("P3", "P3 — Especialización avanzada"),
    ]

    roadmap = models.ForeignKey(
        Roadmap, on_delete=models.CASCADE, related_name="etapas", verbose_name="roadmap"
    )
    numero = models.PositiveSmallIntegerField(verbose_name="número")
    titulo = models.CharField(max_length=200, verbose_name="título")
    bloque = models.CharField(max_length=140, blank=True, verbose_name="bloque")
    seccion = models.CharField(max_length=180, blank=True, verbose_name="sección")
    prioridad = models.CharField(
        max_length=2, choices=PRIORIDADES, default="P1", verbose_name="prioridad"
    )
    prioridad_detalle = models.CharField(
        max_length=160, blank=True, verbose_name="detalle de prioridad"
    )
    objetivo = models.TextField(blank=True, verbose_name="objetivo")
    proyecto = models.TextField(blank=True, verbose_name="proyecto de la etapa")
    proyecto_titulo = models.CharField(
        max_length=60, blank=True, verbose_name="título del proyecto"
    )
    notas = models.TextField(
        blank=True,
        verbose_name="notas del documento",
        help_text="Ampliaciones o trayectos complementarios documentados para la etapa.",
    )
    nota_mvp = models.TextField(
        blank=True,
        verbose_name="nota sobre el MVP",
        help_text="Aclaración sobre el estado de desarrollo en el MVP (P-002).",
    )
    desarrollada_en_mvp = models.BooleanField(
        default=False, verbose_name="desarrollada en el MVP"
    )
    orden = models.PositiveSmallIntegerField(default=0, verbose_name="orden")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "etapa"
        verbose_name_plural = "etapas"
        ordering = ["orden", "numero"]
        constraints = [
            models.UniqueConstraint(
                fields=["roadmap", "numero"], name="etapa_unica_por_roadmap"
            )
        ]

    def __str__(self) -> str:
        return f"Etapa {self.numero} — {self.titulo}"

    @property
    def total_modulos(self) -> int:
        return self.modulos.count()

    @property
    def total_lecciones(self) -> int:
        return Leccion.objects.filter(modulo__etapa=self).count()

    @property
    def total_actividades(self) -> int:
        return Actividad.objects.filter(leccion__modulo__etapa=self).count()

    def esta_bloqueada_para(self, etapas_completadas: set[int]) -> bool:
        """Devuelve True si algún prerrequisito no está completado."""
        requeridas = self.prerrequisitos.values_list("etapa_requerida__numero", flat=True)
        return any(numero not in etapas_completadas for numero in requeridas)


class Modulo(models.Model):
    """Módulo temático dentro de una etapa (por ejemplo, 0.1)."""

    etapa = models.ForeignKey(
        Etapa, on_delete=models.CASCADE, related_name="modulos", verbose_name="etapa"
    )
    numero = models.CharField(max_length=20, verbose_name="número")
    titulo = models.CharField(max_length=200, verbose_name="título")
    objetivo = models.TextField(blank=True, verbose_name="objetivo")
    orden = models.PositiveSmallIntegerField(default=0, verbose_name="orden")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "módulo"
        verbose_name_plural = "módulos"
        ordering = ["orden", "numero"]
        constraints = [
            models.UniqueConstraint(
                fields=["etapa", "numero"], name="modulo_unico_por_etapa"
            )
        ]

    def __str__(self) -> str:
        return f"{self.numero} {self.titulo}"

    @property
    def total_lecciones(self) -> int:
        return self.lecciones.count()


class Leccion(models.Model):
    """Unidad de aprendizaje extraída del documento maestro."""

    clave_contenido = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, verbose_name="clave estable de contenido")

    TIPOS = [
        ("concepto", "Concepto"),
        ("practica", "Práctica"),
        ("laboratorio", "Laboratorio"),
        ("proyecto", "Proyecto"),
        ("evaluacion", "Evaluación"),
    ]

    modulo = models.ForeignKey(
        Modulo, on_delete=models.CASCADE, related_name="lecciones", verbose_name="módulo"
    )
    titulo = models.CharField(max_length=220, verbose_name="título")
    descripcion = models.TextField(blank=True, verbose_name="descripción")
    tipo = models.CharField(
        max_length=20, choices=TIPOS, default="concepto", verbose_name="tipo"
    )
    orden = models.PositiveSmallIntegerField(default=0, verbose_name="orden")
    duracion_estimada_minutos = models.PositiveIntegerField(
        null=True, blank=True, verbose_name="duración estimada (minutos)"
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "lección"
        verbose_name_plural = "lecciones"
        ordering = ["orden", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["modulo", "titulo"], name="leccion_unica_por_modulo"
            )
        ]

    def __str__(self) -> str:
        return self.titulo


class Actividad(models.Model):
    """Actividad concreta asociada a una lección."""

    TIPOS = [
        ("lectura", "Lectura"),
        ("ejercicio", "Ejercicio"),
        ("laboratorio", "Laboratorio"),
        ("proyecto", "Proyecto"),
        ("evaluacion", "Evaluación"),
    ]

    leccion = models.ForeignKey(
        Leccion, on_delete=models.CASCADE, related_name="actividades", verbose_name="lección"
    )
    titulo = models.CharField(max_length=220, verbose_name="título")
    descripcion = models.TextField(blank=True, verbose_name="descripción")
    tipo = models.CharField(
        max_length=20, choices=TIPOS, default="lectura", verbose_name="tipo"
    )
    obligatoria = models.BooleanField(default=True, verbose_name="obligatoria")
    orden = models.PositiveSmallIntegerField(default=0, verbose_name="orden")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "actividad"
        verbose_name_plural = "actividades"
        ordering = ["orden", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["leccion", "titulo"], name="actividad_unica_por_leccion"
            )
        ]

    def __str__(self) -> str:
        return self.titulo


class Prerrequisito(models.Model):
    """Dependencia explícita entre etapas (RD-005)."""

    etapa = models.ForeignKey(
        Etapa,
        on_delete=models.CASCADE,
        related_name="prerrequisitos",
        verbose_name="etapa dependiente",
    )
    etapa_requerida = models.ForeignKey(
        Etapa,
        on_delete=models.CASCADE,
        related_name="desbloquea",
        verbose_name="etapa requerida",
    )
    justificacion = models.TextField(blank=True, verbose_name="justificación documental")
    documentado = models.BooleanField(
        default=True, verbose_name="documentado en la fuente"
    )
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "prerrequisito"
        verbose_name_plural = "prerrequisitos"
        ordering = ["etapa__numero", "etapa_requerida__numero"]
        constraints = [
            models.UniqueConstraint(
                fields=["etapa", "etapa_requerida"],
                name="prerrequisito_unico_por_etapa",
            ),
            models.CheckConstraint(
                condition=~models.Q(etapa=models.F("etapa_requerida")),
                name="prerrequisito_no_autoreferente",
            ),
        ]

    def clean(self) -> None:
        if self.etapa_id and self.etapa_id == self.etapa_requerida_id:
            raise ValidationError("Una etapa no puede ser prerrequisito de sí misma.")

    def __str__(self) -> str:
        return f"Etapa {self.etapa.numero} requiere etapa {self.etapa_requerida.numero}"


class CriterioFinalizacion(models.Model):
    """Criterio verificable para dar una etapa por completada (RD-006)."""

    TIPOS = [
        ("proyecto", "Proyecto"),
        ("evaluacion", "Evaluación"),
        ("evidencia", "Evidencia"),
        ("manual", "Verificación manual"),
    ]

    etapa = models.ForeignKey(
        Etapa, on_delete=models.CASCADE, related_name="criterios", verbose_name="etapa"
    )
    titulo = models.CharField(max_length=160, verbose_name="título")
    descripcion = models.TextField(blank=True, verbose_name="descripción")
    tipo = models.CharField(
        max_length=20, choices=TIPOS, default="proyecto", verbose_name="tipo"
    )
    obligatorio = models.BooleanField(default=True, verbose_name="obligatorio")
    orden = models.PositiveSmallIntegerField(default=0, verbose_name="orden")

    class Meta:
        verbose_name = "criterio de finalización"
        verbose_name_plural = "criterios de finalización"
        ordering = ["orden", "id"]

    def __str__(self) -> str:
        return f"{self.etapa.numero}: {self.titulo}"


class CumplimientoCriterio(models.Model):
    """Registro auditable del cumplimiento de un criterio de finalización por usuario.

    Permite evidenciar criterios no automatizados (proyecto, evidencia, manual)
    y también registrar satisfacciones derivadas de evaluaciones verificables.
    """

    ORIGENES = [
        ("evaluacion", "Evaluación aprobada"),
        ("manual", "Verificación manual"),
        ("evidencia", "Evidencia registrada"),
        ("proyecto", "Proyecto verificado"),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cumplimientos_criterio",
        verbose_name="usuario",
    )
    criterio = models.ForeignKey(
        CriterioFinalizacion,
        on_delete=models.CASCADE,
        related_name="cumplimientos",
        verbose_name="criterio",
    )
    satisfecho = models.BooleanField(default=True, verbose_name="satisfecho")
    origen = models.CharField(max_length=20, choices=ORIGENES, verbose_name="origen")
    evidencia = models.TextField(blank=True, verbose_name="evidencia / nota")
    referencia = models.CharField(
        max_length=120, blank=True, verbose_name="referencia (quiz/resultado/etc.)"
    )
    registrado_en = models.DateTimeField(auto_now_add=True, verbose_name="registrado en")
    actualizado_en = models.DateTimeField(auto_now=True, verbose_name="actualizado en")

    class Meta:
        verbose_name = "cumplimiento de criterio"
        verbose_name_plural = "cumplimientos de criterio"
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "criterio"],
                name="cumplimiento_unico_usuario_criterio",
            )
        ]

    def __str__(self) -> str:
        estado = "satisfecho" if self.satisfecho else "pendiente"
        return f"{self.criterio} — {self.usuario} ({estado})"


class Progreso(models.Model):
    """Registro de avance por etapa, módulo, lección o actividad (RF-016)."""

    ESTADOS = [
        ("no_iniciado", "No iniciado"),
        ("en_progreso", "En progreso"),
        ("completado", "Completado"),
        ("bloqueado", "Bloqueado"),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="progresos_roadmap",
        verbose_name="usuario",
    )
    etapa = models.ForeignKey(
        Etapa, on_delete=models.CASCADE, related_name="progresos", verbose_name="etapa"
    )
    modulo = models.ForeignKey(
        Modulo,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="progresos",
        verbose_name="módulo",
    )
    leccion = models.ForeignKey(
        Leccion,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="progresos",
        verbose_name="lección",
    )
    actividad = models.ForeignKey(
        Actividad,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="progresos",
        verbose_name="actividad",
    )
    estado = models.CharField(
        max_length=20, choices=ESTADOS, default="no_iniciado", verbose_name="estado"
    )
    porcentaje = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="porcentaje",
    )
    tiempo_dedicado_minutos = models.PositiveIntegerField(
        default=0, verbose_name="tiempo dedicado (minutos)"
    )
    fecha_inicio = models.DateTimeField(auto_now_add=True, verbose_name="fecha de inicio")
    fecha_actualizacion = models.DateTimeField(
        auto_now=True, verbose_name="última actualización"
    )
    fecha_completado = models.DateTimeField(
        null=True, blank=True, verbose_name="fecha de finalización"
    )

    class Meta:
        verbose_name = "progreso"
        verbose_name_plural = "progresos"
        ordering = ["-fecha_actualizacion"]
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "etapa"],
                condition=models.Q(
                    modulo__isnull=True,
                    leccion__isnull=True,
                    actividad__isnull=True,
                ),
                name="progreso_unico_etapa",
            ),
            models.UniqueConstraint(
                fields=["usuario", "modulo"],
                condition=models.Q(
                    modulo__isnull=False,
                    leccion__isnull=True,
                    actividad__isnull=True,
                ),
                name="progreso_unico_modulo",
            ),
            models.UniqueConstraint(
                fields=["usuario", "leccion"],
                condition=models.Q(
                    leccion__isnull=False,
                    actividad__isnull=True,
                ),
                name="progreso_unico_leccion",
            ),
            models.UniqueConstraint(
                fields=["usuario", "actividad"],
                condition=models.Q(actividad__isnull=False),
                name="progreso_unico_actividad",
            ),
        ]

    def __str__(self) -> str:
        objetivo = "etapa"
        if self.actividad_id:
            objetivo = f"actividad {self.actividad_id}"
        elif self.leccion_id:
            objetivo = f"lección {self.leccion_id}"
        elif self.modulo_id:
            objetivo = f"módulo {self.modulo_id}"
        return f"{self.usuario} — {objetivo} ({self.estado})"

    def save(self, *args, **kwargs):
        if self.estado == "completado":
            self.porcentaje = 100
            if self.fecha_completado is None:
                self.fecha_completado = timezone.now()
        elif self.estado == "no_iniciado":
            self.porcentaje = 0
            self.fecha_completado = None
        super().save(*args, **kwargs)


class ContenidoLeccion(models.Model):
    """Contenido didáctico estructurado para una lección del roadmap."""

    leccion = models.OneToOneField(
        Leccion,
        on_delete=models.CASCADE,
        related_name="contenido",
        verbose_name="lección",
    )
    objetivos_aprendizaje = models.TextField(
        blank=True, verbose_name="objetivos de aprendizaje"
    )
    conocimientos_previos = models.TextField(
        blank=True,
        verbose_name="conocimientos previos",
        help_text="Qué debe dominar el estudiante antes de esta lección.",
    )
    introduccion = models.TextField(blank=True, verbose_name="introducción")
    teoria_tecnica = models.TextField(
        blank=True,
        verbose_name="teoría técnica",
        help_text="Explicación rigurosa del concepto, terminología y fundamentos.",
    )
    explicacion_sencilla = models.TextField(
        blank=True,
        verbose_name="explicación sencilla",
        help_text="Explicación clara, gradual y sin asumir conocimientos no presentados.",
    )
    conceptos_fundamentales = models.TextField(
        blank=True, verbose_name="conceptos fundamentales"
    )
    aplicaciones_practicas = models.TextField(
        blank=True, verbose_name="aplicaciones prácticas"
    )
    errores_frecuentes = models.TextField(
        blank=True, verbose_name="errores frecuentes"
    )
    evaluacion_aprendizaje = models.TextField(
        blank=True, verbose_name="evaluación del aprendizaje"
    )
    bibliografia_complementaria = models.TextField(
        blank=True, verbose_name="bibliografía complementaria"
    )
    nivel_dificultad = models.CharField(
        max_length=16,
        choices=[("basico", "Básico"), ("intermedio", "Intermedio"), ("avanzado", "Avanzado")],
        default="basico",
        verbose_name="nivel de dificultad",
    )
    notas = models.TextField(blank=True, verbose_name="notas complementarias")
    publicado = models.BooleanField(default=False, verbose_name="publicado")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "contenido de lección"
        verbose_name_plural = "contenidos de lecciones"

    def __str__(self) -> str:
        return f"Contenido: {self.leccion.titulo}"

    @property
    def esta_completo(self) -> bool:
        """Mínimo histórico para versionar (compatibilidad con contenido v1)."""
        return bool(self.teoria_tecnica.strip() and self.explicacion_sencilla.strip())

    @property
    def calidad_academica_completa(self) -> bool:
        """Puerta de calidad de la estructura ampliada de 11 secciones."""
        obligatorios = (
            self.objetivos_aprendizaje,
            self.introduccion,
            self.teoria_tecnica,
            self.explicacion_sencilla,
            self.conceptos_fundamentales,
            self.aplicaciones_practicas,
            self.evaluacion_aprendizaje,
        )
        return all(valor.strip() for valor in obligatorios)



class FuenteConocimiento(models.Model):
    """Fuente técnica consultada para elaborar o revisar contenido académico."""

    ESTADOS_LICENCIA = [
        ("pendiente", "Pendiente de revisión"),
        ("compatible", "Reutilización compatible"),
        ("solo_referencia", "Solo consulta; contenido original"),
        ("requiere_permiso", "Requiere permiso"),
        ("no_reutilizable", "No reutilizable"),
    ]

    clave = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    publicador = models.CharField(max_length=180, verbose_name="publicador")
    titulo = models.CharField(max_length=240, verbose_name="título de la fuente")
    url_canonica = models.URLField(max_length=1000, verbose_name="URL canónica")
    edicion = models.CharField(max_length=100, blank=True, verbose_name="edición o versión")
    identificador_licencia = models.CharField(
        max_length=120, blank=True, verbose_name="identificador de licencia"
    )
    url_licencia = models.URLField(max_length=1000, blank=True, verbose_name="URL de licencia")
    estado_revision_licencia = models.CharField(
        max_length=20, choices=ESTADOS_LICENCIA, default="pendiente",
        verbose_name="estado de revisión de licencia",
    )
    evidencia_licencia = models.URLField(
        max_length=1000, blank=True, verbose_name="evidencia de revisión de licencia"
    )
    alcance_licencia = models.TextField(blank=True, verbose_name="alcance autorizado")
    nota_revision_licencia = models.TextField(blank=True, verbose_name="decisión editorial de licencia")
    revisada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True,
        related_name="fuentes_licencia_revisadas", verbose_name="licencia revisada por",
    )
    revisada_en = models.DateTimeField(null=True, blank=True, verbose_name="licencia revisada el")
    consultada_en = models.DateTimeField(null=True, blank=True, verbose_name="consultada el")
    activa = models.BooleanField(default=True, verbose_name="fuente activa")
    notas = models.TextField(blank=True, verbose_name="notas editoriales")
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "fuente de conocimiento"
        verbose_name_plural = "fuentes de conocimiento"
        ordering = ["publicador", "titulo"]
        constraints = [
            models.UniqueConstraint(
                fields=["url_canonica", "edicion"],
                name="fuente_unica_url_edicion",
            )
        ]

    def __str__(self):
        return f"{self.publicador}: {self.titulo}"


class VersionContenidoLeccionQuerySet(models.QuerySet):
    """Impide mutaciones masivas que omitan el flujo editorial."""

    def update(self, **kwargs):
        raise ValidationError(
            "Las versiones de contenido solo pueden cambiar mediante servicios editoriales."
        )

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError(
            "Las versiones de contenido solo pueden cambiar mediante servicios editoriales."
        )

    def bulk_create(self, objs, **kwargs):
        objs = list(objs)
        if any(obj.estado != "borrador" for obj in objs):
            raise ValidationError("Las versiones deben crearse inicialmente como borrador.")
        return super().bulk_create(objs, **kwargs)

    def delete(self):
        raise ValidationError(
            "No se permite eliminar versiones mediante operaciones masivas."
        )


class VersionContenidoLeccion(models.Model):
    """Snapshot versionado del contenido de una lección; no reemplaza el borrador editable."""

    ESTADOS = [
        ("borrador", "Borrador"),
        ("revision", "En revisión"),
        ("aprobada", "Aprobada"),
        ("publicada", "Publicada"),
        ("sustituida", "Sustituida"),
        ("retirada", "Retirada"),
    ]

    objects = VersionContenidoLeccionQuerySet.as_manager()

    clave = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    leccion = models.ForeignKey(
        Leccion,
        on_delete=models.PROTECT,
        related_name="versiones_contenido",
        verbose_name="lección",
    )
    numero_version = models.PositiveIntegerField(verbose_name="número de versión")
    esquema_version = models.PositiveSmallIntegerField(default=1, verbose_name="versión del esquema")
    estado = models.CharField(max_length=12, choices=ESTADOS, default="borrador")
    snapshot = models.JSONField(verbose_name="snapshot académico")
    sha256 = models.CharField(
        max_length=64,
        validators=[RegexValidator(r"^[0-9a-f]{64}$", "Debe ser un SHA-256 hexadecimal en minúsculas.")],
        verbose_name="SHA-256 del snapshot",
    )
    resumen_cambios = models.TextField(blank=True, verbose_name="resumen de cambios")
    motivo_retiro = models.TextField(blank=True, verbose_name="motivo de retiro")
    revisada_en = models.DateTimeField(null=True, blank=True, verbose_name="revisada el")
    publicada_en = models.DateTimeField(null=True, blank=True, verbose_name="publicada el")
    fuentes = models.ManyToManyField(
        FuenteConocimiento,
        through="ReferenciaFuenteContenido",
        related_name="versiones",
        blank=True,
    )
    enviada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="versiones_contenido_enviadas",
        verbose_name="enviada por",
    )
    enviada_en = models.DateTimeField(null=True, blank=True, verbose_name="enviada a revisión el")
    revisada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="versiones_contenido_revisadas",
        verbose_name="revisada por",
    )
    publicada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="versiones_contenido_publicadas",
        verbose_name="publicada por",
    )
    retirada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="versiones_contenido_retiradas",
        verbose_name="retirada por",
    )
    retirada_en = models.DateTimeField(null=True, blank=True, verbose_name="retirada el")
    creada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True,
        related_name="versiones_contenido_creadas", verbose_name="creada por",
    )
    creada_en = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.pk and self.estado != "borrador":
            raise ValidationError("Una versión debe crearse inicialmente como borrador.")
        if self.pk:
            anterior = type(self).objects.only(
                "estado", "leccion_id", "numero_version", "esquema_version",
                "snapshot", "sha256", "resumen_cambios",
                "enviada_por_id", "enviada_en", "revisada_por_id", "revisada_en",
                "publicada_por_id", "publicada_en", "retirada_por_id", "retirada_en",
                "motivo_retiro", "creada_por_id",
            ).get(pk=self.pk)
            estados_bloqueados = {"revision", "aprobada", "publicada", "sustituida", "retirada"}
            campos_inmutables = (
                "leccion_id", "numero_version", "esquema_version",
                "snapshot", "sha256", "resumen_cambios",
            )
            if anterior.estado in estados_bloqueados:
                modificados = [
                    campo for campo in campos_inmutables
                    if getattr(anterior, campo) != getattr(self, campo)
                ]
                if modificados:
                    raise ValidationError(
                        "Una versión enviada a revisión no puede modificar su snapshot, "
                        "hash, identidad ni resumen de cambios."
                    )

            transiciones = {
                "borrador": {"revision"},
                "revision": {"aprobada"},
                "aprobada": {"publicada"},
                "publicada": {"sustituida", "retirada"},
            }
            if anterior.estado != self.estado:
                if self.estado not in transiciones.get(anterior.estado, set()):
                    raise ValidationError(
                        f"Transición editorial no permitida: {anterior.estado} → {self.estado}."
                    )
                requisitos = {
                    "revision": (self.enviada_por_id, self.enviada_en),
                    "aprobada": (self.revisada_por_id, self.revisada_en),
                    "publicada": (self.publicada_por_id, self.publicada_en),
                    "retirada": (
                        self.retirada_por_id,
                        self.retirada_en,
                        self.motivo_retiro.strip(),
                    ),
                }
                if self.estado in requisitos and not all(requisitos[self.estado]):
                    raise ValidationError(
                        "La transición editorial requiere sus metadatos de auditoría."
                    )

            if anterior.creada_por_id != self.creada_por_id:
                raise ValidationError("El editor que creó la versión no puede modificarse.")

            auditoria = (
                "enviada_por_id", "enviada_en", "revisada_por_id", "revisada_en",
                "publicada_por_id", "publicada_en", "retirada_por_id", "retirada_en",
                "creada_por_id",
            )
            for campo in auditoria:
                valor_anterior = getattr(anterior, campo)
                if valor_anterior is not None and getattr(self, campo) != valor_anterior:
                    raise ValidationError(
                        "Los metadatos de auditoría editorial no se pueden sobrescribir."
                    )
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.estado != "borrador":
            raise ValidationError("Solo se pueden eliminar versiones que sigan en borrador.")
        return super().delete(*args, **kwargs)

    class Meta:
        verbose_name = "versión de contenido de lección"
        verbose_name_plural = "versiones de contenido de lección"
        ordering = ["leccion_id", "-numero_version"]
        constraints = [
            models.UniqueConstraint(
                fields=["leccion", "numero_version"],
                name="contenido_version_unica_leccion",
            ),
            models.UniqueConstraint(
                fields=["leccion"],
                condition=models.Q(estado="publicada"),
                name="contenido_una_publicada_por_leccion",
            ),
        ]
        indexes = [
            models.Index(fields=["estado", "publicada_en"], name="contenido_estado_pub_idx")
        ]

    def clean(self):
        super().clean()
        if len(self.sha256) != 64 or any(c not in "0123456789abcdef" for c in self.sha256):
            raise ValidationError({"sha256": "Debe ser un SHA-256 hexadecimal de 64 caracteres."})

    def __str__(self):
        return f"{self.leccion} — v{self.numero_version} ({self.estado})"


class ContenidoLeccionActivoQuerySet(models.QuerySet):
    """Evita alterar el puntero publicado mediante operaciones masivas."""

    def update(self, **kwargs):
        raise ValidationError("El contenido activo solo cambia mediante publicación editorial.")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("No se permiten actualizaciones masivas del contenido activo.")

    def bulk_create(self, objs, **kwargs):
        objs = list(objs)
        for obj in objs:
            obj.full_clean()
        return super().bulk_create(objs, **kwargs)

    def delete(self):
        raise ValidationError("El contenido activo solo se retira mediante el flujo editorial.")


class ContenidoLeccionActivo(models.Model):
    """Puntero transaccional a la versión editorial que se muestra al estudiante."""

    objects = ContenidoLeccionActivoQuerySet.as_manager()

    leccion = models.OneToOneField(
        Leccion, on_delete=models.PROTECT, related_name="contenido_activo",
        verbose_name="lección",
    )
    version = models.OneToOneField(
        VersionContenidoLeccion, on_delete=models.PROTECT, related_name="puntero_activo",
        verbose_name="versión publicada activa",
    )
    activado_en = models.DateTimeField(auto_now=True, verbose_name="activado el")

    class Meta:
        verbose_name = "contenido activo de lección"
        verbose_name_plural = "contenidos activos de lección"

    def clean(self):
        super().clean()
        if self.version_id and self.leccion_id:
            if self.version.leccion_id != self.leccion_id:
                raise ValidationError({"version": "La versión debe pertenecer a la misma lección."})
            if self.version.estado != "publicada":
                raise ValidationError({"version": "Solo una versión publicada puede estar activa."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.version.estado == "publicada":
            raise ValidationError("El contenido activo solo se retira mediante el flujo editorial.")
        return super().delete(*args, **kwargs)

    def __str__(self):
        return f"{self.leccion} → v{self.version.numero_version}"


class ReferenciaFuenteContenidoQuerySet(models.QuerySet):
    """Evita alterar referencias asociadas a versiones que ya entraron en revisión."""

    def update(self, **kwargs):
        if self.exclude(version__estado="borrador").exists():
            raise ValidationError("No se pueden modificar referencias de versiones congeladas.")
        return super().update(**kwargs)

    def bulk_update(self, objs, fields, batch_size=None):
        objs = list(objs)
        if any(obj.version.estado != "borrador" for obj in objs):
            raise ValidationError("No se pueden modificar referencias de versiones congeladas.")
        return super().bulk_update(objs, fields, batch_size=batch_size)

    def bulk_create(self, objs, **kwargs):
        objs = list(objs)
        if any(obj.version.estado != "borrador" for obj in objs):
            raise ValidationError("No se pueden crear referencias en versiones congeladas.")
        return super().bulk_create(objs, **kwargs)

    def delete(self):
        if self.exclude(version__estado="borrador").exists():
            raise ValidationError("No se pueden eliminar referencias de versiones congeladas.")
        return super().delete()


class ReferenciaFuenteContenido(models.Model):
    """Atribución explícita de una fuente dentro de una versión académica."""

    objects = ReferenciaFuenteContenidoQuerySet.as_manager()

    ROLES = [
        ("principal", "Fuente principal"),
        ("complementaria", "Fuente complementaria"),
        ("normativa", "Especificación o norma"),
    ]

    version = models.ForeignKey(
        VersionContenidoLeccion,
        on_delete=models.PROTECT,
        related_name="referencias",
    )
    fuente = models.ForeignKey(
        FuenteConocimiento,
        on_delete=models.PROTECT,
        related_name="referencias_contenido",
    )
    USOS_DECLARADOS = [
        ("original", "Contenido original de CodeGuard"),
        ("cita_breve", "Cita breve atribuida"),
        ("adaptacion", "Adaptación de la fuente"),
        ("reproduccion", "Reproducción de material"),
    ]

    rol = models.CharField(max_length=16, choices=ROLES, default="principal")
    uso_declarado = models.CharField(
        max_length=16, choices=USOS_DECLARADOS, default="original",
        verbose_name="uso declarado de la fuente",
    )
    localizador = models.CharField(max_length=500, blank=True, verbose_name="sección o localizador")
    nota_atribucion = models.TextField(blank=True, verbose_name="nota de atribución")
    estado_licencia_snapshot = models.CharField(
        max_length=20, choices=FuenteConocimiento.ESTADOS_LICENCIA,
        default="pendiente", verbose_name="estado de licencia al enviar a revisión",
    )
    evidencia_licencia_snapshot = models.URLField(
        max_length=1000, blank=True, verbose_name="evidencia de licencia al enviar a revisión",
    )
    alcance_licencia_snapshot = models.TextField(blank=True, verbose_name="alcance de licencia al enviar a revisión")
    nota_licencia_snapshot = models.TextField(blank=True, verbose_name="decisión de licencia al enviar a revisión")
    licencia_revisada_por_snapshot = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True,
        related_name="referencias_licencia_congeladas", verbose_name="editor de licencia al enviar a revisión",
    )
    licencia_revisada_en_snapshot = models.DateTimeField(
        null=True, blank=True, verbose_name="fecha de revisión de licencia al enviar a revisión",
    )

    def save(self, *args, **kwargs):
        if self.pk:
            original = type(self).objects.select_related("version").get(pk=self.pk)
            if original.version.estado != "borrador":
                campos = (
                    "version_id", "fuente_id", "rol", "uso_declarado", "localizador",
                    "nota_atribucion", "estado_licencia_snapshot",
                    "evidencia_licencia_snapshot", "alcance_licencia_snapshot",
                    "nota_licencia_snapshot", "licencia_revisada_por_snapshot_id",
                    "licencia_revisada_en_snapshot",
                )
                if any(getattr(original, campo) != getattr(self, campo) for campo in campos):
                    raise ValidationError("La procedencia de una versión en revisión es inmutable.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.version.estado != "borrador":
            raise ValidationError("No se pueden eliminar referencias de versiones congeladas.")
        return super().delete(*args, **kwargs)

    class Meta:
        verbose_name = "referencia de fuente de contenido"
        verbose_name_plural = "referencias de fuentes de contenido"
        constraints = [
            models.UniqueConstraint(
                fields=["version", "fuente"],
                name="referencia_fuente_unica_version",
            )
        ]

    def __str__(self):
        return f"{self.fuente} → {self.version}"


class EjemploLeccion(models.Model):
    """Ejemplo explicado que acompaña la teoría de una lección."""

    clave_contenido = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, verbose_name="clave estable de contenido")

    leccion = models.ForeignKey(
        Leccion,
        on_delete=models.CASCADE,
        related_name="ejemplos",
        verbose_name="lección",
    )
    titulo = models.CharField(max_length=180, verbose_name="título")
    contexto = models.TextField(blank=True, verbose_name="contexto")
    lenguaje = models.CharField(max_length=40, blank=True, verbose_name="lenguaje")
    codigo = models.TextField(blank=True, verbose_name="código")
    salida_esperada = models.TextField(blank=True, verbose_name="salida esperada")
    explicacion = models.TextField(blank=True, verbose_name="explicación paso a paso")
    orden = models.PositiveSmallIntegerField(default=0, verbose_name="orden")
    publicado = models.BooleanField(default=True, verbose_name="publicado")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "ejemplo de lección"
        verbose_name_plural = "ejemplos de lección"
        ordering = ["orden", "id"]

    def __str__(self) -> str:
        return f"{self.leccion.titulo}: {self.titulo}"


class EjercicioLeccion(models.Model):
    """Enunciado de práctica; evaluación en fase 2 y tutoría en fase 3."""

    clave_contenido = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, verbose_name="clave estable de contenido")

    NIVELES = [
        ("basico", "Básico"),
        ("intermedio", "Intermedio"),
        ("avanzado", "Avanzado"),
    ]

    leccion = models.ForeignKey(
        Leccion,
        on_delete=models.CASCADE,
        related_name="ejercicios",
        verbose_name="lección",
    )
    titulo = models.CharField(max_length=180, verbose_name="título")
    enunciado = models.TextField(verbose_name="enunciado")
    instrucciones = models.TextField(blank=True, verbose_name="instrucciones")
    lenguaje = models.CharField(max_length=40, blank=True, verbose_name="lenguaje")
    nivel = models.CharField(
        max_length=16, choices=NIVELES, default="basico", verbose_name="nivel"
    )
    codigo_inicial = models.TextField(blank=True, verbose_name="código inicial")
    pista_1 = models.TextField(blank=True, verbose_name="pista 1")
    pista_2 = models.TextField(blank=True, verbose_name="pista 2")
    pista_3 = models.TextField(blank=True, verbose_name="pista 3")
    obligatorio = models.BooleanField(default=True, verbose_name="obligatorio")
    orden = models.PositiveSmallIntegerField(default=0, verbose_name="orden")
    publicado = models.BooleanField(default=True, verbose_name="publicado")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "ejercicio de lección"
        verbose_name_plural = "ejercicios de lección"
        ordering = ["orden", "id"]

    def __str__(self) -> str:
        return f"{self.leccion.titulo}: {self.titulo}"

    @property
    def total_pistas_disponibles(self) -> int:
        return sum(bool(pista.strip()) for pista in (self.pista_1, self.pista_2, self.pista_3))

# Registrar los modelos auxiliares del flujo de intentos, evaluación y evaluaciones.
from .models_attempts import ConfiguracionEvaluacion, IntentoEjercicio  # noqa: E402,F401
from .models_evaluacion import (  # noqa: E402,F401
    Pregunta,
    Quiz,
    ResultadoEvaluacion,
    ResultadoPregunta,
)


class PaqueteConocimientoInstaladoQuerySet(models.QuerySet):
    """Impide alterar el historial de paquetes fuera de sus transiciones."""

    def update(self, **kwargs):
        raise ValidationError("Los registros de paquetes solo cambian mediante transiciones controladas.")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("No se permiten actualizaciones masivas de registros de paquetes.")

    def bulk_create(self, objs, **kwargs):
        objs = list(objs)
        for obj in objs:
            if obj.estado != "descargado" or obj.installed_at is not None or obj.error_code:
                raise ValidationError(
                    "Los paquetes deben registrarse inicialmente como descargados, sin fecha de instalación ni error."
                )
            obj.full_clean()
        return super().bulk_create(objs, **kwargs)

    def delete(self):
        raise ValidationError("El historial de paquetes no se elimina mediante operaciones masivas.")


class PaqueteConocimientoInstalado(models.Model):
    """Registro local de identidad inmutable y transiciones controladas de paquetes."""

    objects = PaqueteConocimientoInstaladoQuerySet.as_manager()

    ESTADOS = [
        ("descargado", "Descargado"),
        ("verificado", "Verificado"),
        ("activo", "Activo"),
        ("rechazado", "Rechazado"),
        ("sustituido", "Sustituido"),
    ]
    CANALES = [("stable", "Stable"), ("beta", "Beta")]

    package_id = models.UUIDField(unique=True, verbose_name="UUID del paquete")
    package_version = models.CharField(max_length=40, verbose_name="versión del paquete")
    channel = models.CharField(max_length=16, choices=CANALES, verbose_name="canal")
    sequence = models.PositiveBigIntegerField(verbose_name="secuencia monotónica")
    content_schema_version = models.PositiveSmallIntegerField(verbose_name="versión del esquema")
    sha256 = models.CharField(
        max_length=64,
        validators=[RegexValidator(r"^[0-9a-f]{64}$", "Debe ser un SHA-256 hexadecimal en minúsculas.")],
        verbose_name="SHA-256 del ZIP",
    )
    manifest_sha256 = models.CharField(
        max_length=64,
        validators=[RegexValidator(r"^[0-9a-f]{64}$", "Debe ser un SHA-256 hexadecimal en minúsculas.")],
        verbose_name="SHA-256 del manifiesto",
    )
    signature_key_id = models.CharField(max_length=80, verbose_name="identificador de clave de firma")
    artifact_storage_key = models.CharField(max_length=255, blank=True, default="", verbose_name="clave relativa del artefacto local")
    published_at = models.DateTimeField(verbose_name="publicado el")
    installed_at = models.DateTimeField(null=True, blank=True, verbose_name="instalado el")
    estado = models.CharField(max_length=16, choices=ESTADOS, default="descargado")
    error_code = models.CharField(max_length=80, blank=True, verbose_name="código de error")
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "paquete de conocimiento instalado"
        verbose_name_plural = "paquetes de conocimiento instalados"
        ordering = ["channel", "-sequence"]
        constraints = [
            models.UniqueConstraint(fields=["channel", "sequence"], name="paquete_secuencia_canal_unica"),
            models.UniqueConstraint(
                fields=["channel"],
                condition=models.Q(estado="activo"),
                name="paquete_un_activo_por_canal",
            ),
        ]
        indexes = [
            models.Index(fields=["channel", "-sequence"], name="paquete_canal_seq_idx"),
        ]

    def save(self, *args, **kwargs):
        if not self.pk:
            if self.estado != "descargado" or self.installed_at is not None or self.error_code:
                raise ValidationError(
                    "Un paquete debe registrarse como descargado, sin fecha de instalación ni error."
                )
        else:
            anterior = type(self).objects.get(pk=self.pk)
            identidad = (
                "package_id", "package_version", "channel", "sequence",
                "content_schema_version", "sha256", "manifest_sha256",
                "signature_key_id", "published_at", "artifact_storage_key",
            )
            if any(getattr(anterior, field) != getattr(self, field) for field in identidad):
                raise ValidationError("La identidad y los hashes de un paquete registrado son inmutables.")
            transiciones = {
                "descargado": {"verificado", "rechazado"},
                "verificado": {"activo", "rechazado"},
                "activo": {"sustituido"},
                "sustituido": {"activo"},
            }
            if anterior.estado != self.estado and self.estado not in transiciones.get(anterior.estado, set()):
                raise ValidationError(f"Transición de paquete no permitida: {anterior.estado} → {self.estado}.")
            if anterior.installed_at and self.installed_at != anterior.installed_at:
                raise ValidationError("La fecha de instalación de un paquete no puede modificarse.")
            if anterior.error_code and self.error_code != anterior.error_code:
                raise ValidationError("El código de error registrado no puede sobrescribirse.")
            if self.estado == "activo" and self.installed_at is None:
                raise ValidationError("Un paquete activo debe registrar su fecha de instalación.")
            if self.installed_at and self.estado not in {"activo", "sustituido"}:
                raise ValidationError("Solo paquetes activos o sustituidos pueden tener fecha de instalación.")
            if self.error_code and self.estado != "rechazado":
                raise ValidationError("El código de error solo se conserva en paquetes rechazados.")
        self.full_clean(validate_unique=False, validate_constraints=False)
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("El historial de paquetes no se elimina físicamente.")

    def clean(self):
        super().clean()
        for field in ("sha256", "manifest_sha256"):
            value = getattr(self, field)
            if len(value) != 64 or any(char not in "0123456789abcdef" for char in value):
                raise ValidationError({field: "Debe ser un SHA-256 hexadecimal de 64 caracteres."})
        if not self.pk and (
            self.estado != "descargado" or self.installed_at is not None or self.error_code
        ):
            raise ValidationError(
                "Un paquete nuevo debe estar descargado, sin fecha de instalación ni error."
            )

    def __str__(self):
        return f"{self.channel} #{self.sequence} — {self.package_version} ({self.estado})"


class EstadoSincronizacionQuerySet(models.QuerySet):
    """Obliga a validar el estado de sincronización mediante save()."""

    def update(self, **kwargs):
        raise ValidationError("El estado de sincronización debe modificarse mediante save().")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("No se permiten actualizaciones masivas del estado de sincronización.")

    def bulk_create(self, objs, **kwargs):
        objs = list(objs)
        for obj in objs:
            obj.full_clean()
        return super().bulk_create(objs, **kwargs)

    def delete(self):
        raise ValidationError("El estado de sincronización no se elimina mediante operaciones masivas.")


class EstadoSincronizacion(models.Model):
    """Estado operativo local por canal; nunca contiene progreso ni datos personales."""

    objects = EstadoSincronizacionQuerySet.as_manager()

    channel = models.CharField(max_length=16, choices=PaqueteConocimientoInstalado.CANALES, unique=True)
    last_check_at = models.DateTimeField(null=True, blank=True, verbose_name="última comprobación")
    last_success_at = models.DateTimeField(null=True, blank=True, verbose_name="última sincronización correcta")
    manifest_etag = models.CharField(max_length=255, blank=True, verbose_name="ETag del manifiesto")
    active_package = models.ForeignKey(
        PaqueteConocimientoInstalado,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="canales_activos",
        verbose_name="paquete activo",
    )
    last_error_code = models.CharField(max_length=80, blank=True, verbose_name="último código de error")
    next_check_after = models.DateTimeField(null=True, blank=True, verbose_name="próxima comprobación permitida")
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()
        if self.active_package_id:
            if self.active_package.channel != self.channel:
                raise ValidationError({"active_package": "El paquete activo debe pertenecer al mismo canal."})
            if self.active_package.estado != "activo":
                raise ValidationError({"active_package": "El paquete referenciado debe estar activo."})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "estado de sincronización"
        verbose_name_plural = "estados de sincronización"

    def __str__(self):
        return f"Sincronización {self.channel}"



class ContenidoLeccionPaqueteQuerySet(models.QuerySet):
    """Snapshots académicos instalados: inmutables y aislados del flujo editorial."""

    def update(self, **kwargs):
        raise ValidationError("Los snapshots instalados son inmutables.")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("Los snapshots instalados son inmutables.")

    def bulk_create(self, objs, **kwargs):
        objs = list(objs)
        for obj in objs:
            obj.full_clean()
        return super().bulk_create(objs, **kwargs)

    def delete(self):
        raise ValidationError("Los snapshots instalados no se eliminan físicamente.")


class ContenidoLeccionPaquete(models.Model):
    """Documento académico exacto instalado desde un paquete firmado."""

    objects = ContenidoLeccionPaqueteQuerySet.as_manager()

    paquete = models.ForeignKey(
        PaqueteConocimientoInstalado,
        on_delete=models.PROTECT,
        related_name="contenidos_leccion",
    )
    leccion = models.ForeignKey(
        Leccion,
        on_delete=models.PROTECT,
        related_name="contenidos_paquete",
    )
    documento = models.JSONField()
    sha256 = models.CharField(max_length=64)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "snapshot de lección instalado"
        verbose_name_plural = "snapshots de lección instalados"
        constraints = [
            models.UniqueConstraint(
                fields=["paquete", "leccion"],
                name="contenido_paquete_leccion_unico",
            ),
        ]

    def clean(self):
        super().clean()
        if not isinstance(self.documento, dict):
            raise ValidationError({"documento": "El documento instalado debe ser un objeto JSON."})
        snapshot = self.documento.get("snapshot")
        identidad = snapshot.get("leccion", {}).get("clave") if isinstance(snapshot, dict) else None
        if identidad != str(self.leccion.clave_contenido):
            raise ValidationError({"documento": "El documento no corresponde a la identidad estable de la lección."})
        if len(self.sha256) != 64 or any(c not in "0123456789abcdef" for c in self.sha256):
            raise ValidationError({"sha256": "Debe ser un SHA-256 hexadecimal válido."})
        canonical = json.dumps(
            self.documento, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        if hashlib.sha256(canonical).hexdigest() != self.sha256:
            raise ValidationError({"sha256": "El hash no coincide con el documento académico instalado."})

    def save(self, *args, **kwargs):
        if self.pk:
            anterior = type(self).objects.get(pk=self.pk)
            if (
                anterior.paquete_id != self.paquete_id
                or anterior.leccion_id != self.leccion_id
                or anterior.documento != self.documento
                or anterior.sha256 != self.sha256
            ):
                raise ValidationError("Los snapshots instalados son inmutables.")
        self.full_clean(validate_unique=False, validate_constraints=False)
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Los snapshots instalados no se eliminan físicamente.")


class FuentePaqueteConocimientoQuerySet(models.QuerySet):
    """Catálogo de fuentes firmado, conservado por versión de paquete."""

    def update(self, **kwargs):
        raise ValidationError("El catálogo de fuentes instalado es inmutable.")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("El catálogo de fuentes instalado es inmutable.")

    def bulk_create(self, objs, **kwargs):
        objs = list(objs)
        for obj in objs:
            obj.full_clean()
        return super().bulk_create(objs, **kwargs)

    def delete(self):
        raise ValidationError("El catálogo de fuentes instalado no se elimina físicamente.")


class FuentePaqueteConocimiento(models.Model):
    """Metadatos de fuente firmados, aislados del registro editorial local."""

    objects = FuentePaqueteConocimientoQuerySet.as_manager()

    paquete = models.ForeignKey(
        PaqueteConocimientoInstalado,
        on_delete=models.PROTECT,
        related_name="fuentes_catalogo",
    )
    source_uuid = models.UUIDField()
    metadatos = models.JSONField()
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "fuente de paquete de conocimiento"
        verbose_name_plural = "fuentes de paquetes de conocimiento"
        constraints = [
            models.UniqueConstraint(
                fields=["paquete", "source_uuid"],
                name="fuente_uuid_paquete_unica",
            ),
        ]

    def clean(self):
        super().clean()
        if not isinstance(self.metadatos, dict) or self.metadatos.get("clave") != str(self.source_uuid):
            raise ValidationError({"metadatos": "Los metadatos no corresponden al UUID de la fuente."})

    def save(self, *args, **kwargs):
        if self.pk:
            anterior = type(self).objects.get(pk=self.pk)
            if (
                anterior.paquete_id != self.paquete_id
                or anterior.source_uuid != self.source_uuid
                or anterior.metadatos != self.metadatos
            ):
                raise ValidationError("El catálogo de fuentes instalado es inmutable.")
        self.full_clean(validate_unique=False, validate_constraints=False)
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("El catálogo de fuentes instalado no se elimina físicamente.")


class SecuenciaPublicacionConocimientoQuerySet(models.QuerySet):
    """Solo admite incrementos unitarios mediante save()."""

    def update(self, **kwargs):
        raise ValidationError("La secuencia solo se incrementa mediante save().")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("La secuencia no admite actualizaciones masivas.")

    def delete(self):
        raise ValidationError("No se puede eliminar la secuencia de publicación.")


class SecuenciaPublicacionConocimiento(models.Model):
    """Contador monotónico por canal para publicaciones centrales."""

    objects = SecuenciaPublicacionConocimientoQuerySet.as_manager()

    channel = models.CharField(
        max_length=16, primary_key=True,
        choices=PaqueteConocimientoInstalado.CANALES,
    )
    siguiente = models.PositiveBigIntegerField(default=1)

    class Meta:
        verbose_name = "secuencia de publicación de conocimiento"
        verbose_name_plural = "secuencias de publicación de conocimiento"

    def clean(self):
        super().clean()
        if self.siguiente < 1:
            raise ValidationError({"siguiente": "La secuencia debe ser positiva."})

    def save(self, *args, **kwargs):
        if not self._state.adding:
            anterior = type(self).objects.get(pk=self.pk)
            if self.siguiente != anterior.siguiente + 1:
                raise ValidationError("La secuencia solo puede avanzar exactamente una unidad.")
        elif self.siguiente != 1:
            raise ValidationError("La secuencia debe inicializarse en uno.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("No se puede eliminar la secuencia de publicación.")


class PublicacionPaqueteConocimientoQuerySet(models.QuerySet):
    """El registro de publicaciones es un historial inmutable."""

    def update(self, **kwargs):
        raise ValidationError("Las publicaciones de conocimiento son inmutables.")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("Las publicaciones de conocimiento son inmutables.")

    def bulk_create(self, objs, **kwargs):
        objs = list(objs)
        for obj in objs:
            obj.full_clean()
        return super().bulk_create(objs, **kwargs)

    def delete(self):
        raise ValidationError("El historial de publicaciones no se elimina masivamente.")


class PublicacionPaqueteConocimiento(models.Model):
    """Registro central e inmutable de cada paquete firmado emitido."""

    objects = PublicacionPaqueteConocimientoQuerySet.as_manager()

    CANALES = PaqueteConocimientoInstalado.CANALES

    package_id = models.UUIDField(unique=True)
    package_version = models.CharField(max_length=40)
    channel = models.CharField(max_length=16, choices=CANALES)
    sequence = models.PositiveBigIntegerField()
    content_schema_version = models.PositiveSmallIntegerField(default=1)
    package_sha256 = models.CharField(max_length=64)
    manifest_sha256 = models.CharField(max_length=64)
    signature_key_id = models.CharField(max_length=80)
    package_url = models.URLField(max_length=2048)
    package_filename = models.CharField(max_length=180)
    manifest_filename = models.CharField(max_length=180)
    signature_filename = models.CharField(max_length=180)
    published_at = models.DateTimeField()
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "publicación de paquete de conocimiento"
        verbose_name_plural = "publicaciones de paquetes de conocimiento"
        ordering = ["channel", "-sequence"]
        constraints = [
            models.UniqueConstraint(
                fields=["channel", "sequence"],
                name="publicacion_secuencia_canal_unica",
            ),
        ]

    def clean(self):
        super().clean()
        if self.sequence < 1:
            raise ValidationError({"sequence": "La secuencia debe ser positiva."})
        for field in ("package_sha256", "manifest_sha256"):
            value = getattr(self, field)
            if len(value) != 64 or any(char not in "0123456789abcdef" for char in value):
                raise ValidationError({field: "Debe ser un SHA-256 hexadecimal válido."})

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValidationError("Una publicación registrada no se puede modificar.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("El historial de publicaciones no se elimina físicamente.")


class EstadoInstalacionRoadmap(models.Model):
    """Metadatos persistentes de integridad del roadmap instalado.

    Permite que el arranque normal verifique en milisegundos que el contenido
    curricular coincide con el manifiesto distribuido y evitar reconstrucciones
    innecesarias de las 1.946 lecciones. No sustituye la verificación real de
    la base de datos: el arranque recalcula la huella del contenido y la compara
    con ``huella_contenido``.
    """

    ESQUEMA_ACTUAL = 1

    roadmap = models.OneToOneField(
        Roadmap,
        on_delete=models.CASCADE,
        related_name="estado_instalacion",
        primary_key=True,
        verbose_name="roadmap",
    )
    huella_manifiesto = models.CharField(
        max_length=64, verbose_name="SHA-256 del manifiesto"
    )
    huella_contenido = models.CharField(
        max_length=64, verbose_name="huella del contenido instalado"
    )
    total_etapas = models.PositiveIntegerField(default=0, verbose_name="etapas")
    total_modulos = models.PositiveIntegerField(default=0, verbose_name="módulos")
    total_lecciones = models.PositiveIntegerField(default=0, verbose_name="lecciones")
    total_prerrequisitos = models.PositiveIntegerField(
        default=0, verbose_name="prerrequisitos"
    )
    registros_sobrantes = models.PositiveIntegerField(
        default=0,
        verbose_name="registros ajenos al manifiesto",
        help_text=(
            "Filas conservadas de versiones anteriores del roadmap. No se "
            "eliminan automáticamente para no borrar progreso del estudiante."
        ),
    )
    esquema_version = models.PositiveSmallIntegerField(
        default=ESQUEMA_ACTUAL, verbose_name="versión del esquema de estado"
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    verificado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "estado de instalación del roadmap"
        verbose_name_plural = "estados de instalación del roadmap"

    def __str__(self) -> str:
        return f"Estado de {self.roadmap}"


class RecursoAudiovisual(models.Model):
    """Video educativo externo curado y vinculado a una lección.

    Solo se admiten enlaces de YouTube. El video es complementario: no
    sustituye la explicación, los ejercicios ni la evaluación. La plataforma
    nunca descarga ni republica el contenido; únicamente enlaza al original.
    """

    IDIOMAS = [("es", "Español")]
    SUBTITULOS = [
        ("manual", "Subtítulos manuales verificados"),
        ("auto", "Subtítulos automáticos"),
        ("desconocido", "Sin verificar"),
        ("ninguno", "Sin subtítulos"),
    ]
    ESTADOS = [
        ("pendiente", "Pendiente"),
        ("en_revision", "En revisión"),
        ("aprobado", "Aprobado"),
        ("rechazado", "Rechazado"),
        ("retirado", "Retirado"),
    ]

    leccion = models.ForeignKey(
        Leccion,
        on_delete=models.CASCADE,
        related_name="recursos_audiovisuales",
        verbose_name="lección",
    )
    titulo = models.CharField(max_length=240, verbose_name="título verificable")
    canal = models.CharField(max_length=160, verbose_name="canal o creador")
    url = models.URLField(max_length=500, verbose_name="URL canónica")
    video_id = models.CharField(max_length=11, blank=True, verbose_name="ID de YouTube")
    idioma = models.CharField(
        max_length=8, choices=IDIOMAS, default="es", verbose_name="idioma del audio"
    )
    subtitulos = models.CharField(
        max_length=16, choices=SUBTITULOS, default="desconocido", verbose_name="subtítulos"
    )
    duracion_segundos = models.PositiveIntegerField(
        null=True, blank=True, verbose_name="duración verificada (s)"
    )
    objetivo_aprendizaje = models.TextField(
        verbose_name="objetivo de aprendizaje relacionado"
    )
    descripcion = models.TextField(blank=True, verbose_name="descripción y encaje curricular")
    estado_revision = models.CharField(
        max_length=16, choices=ESTADOS, default="pendiente", verbose_name="estado editorial"
    )
    disponible = models.BooleanField(default=True, verbose_name="enlace disponible")
    verificado_en = models.DateTimeField(
        null=True, blank=True, verbose_name="verificado el"
    )
    verificado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recursos_audiovisuales_verificados",
        verbose_name="verificado por",
    )
    notas_verificacion = models.TextField(
        blank=True, verbose_name="notas de verificación"
    )
    ESTADOS_PEDAGOGICOS = [
        ("pendiente", "Revisión pedagógica pendiente"),
        ("aprobado", "Revisión pedagógica aprobada"),
        ("rechazado", "Revisión pedagógica rechazada"),
    ]
    estado_pedagogico = models.CharField(
        max_length=12,
        choices=ESTADOS_PEDAGOGICOS,
        default="pendiente",
        verbose_name="revisión pedagógica",
    )
    notas_pedagogicas = models.TextField(
        blank=True,
        verbose_name="notas de revisión pedagógica",
        help_text="Correspondencia con el objetivo, nivel y utilidad didáctica observada.",
    )
    revisado_pedagogicamente_en = models.DateTimeField(
        null=True, blank=True, verbose_name="revisado pedagógicamente el"
    )
    revisado_pedagogicamente_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recursos_audiovisuales_revisados_pedagogicamente",
        verbose_name="revisado pedagógicamente por",
    )
    orden = models.PositiveSmallIntegerField(default=1, verbose_name="orden")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "recurso audiovisual"
        verbose_name_plural = "recursos audiovisuales"
        ordering = ["orden", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["leccion", "video_id"], name="recurso_video_unico_por_leccion"
            ),
        ]

    def __str__(self) -> str:
        return f"{self.titulo} ({self.canal})"

    @staticmethod
    def extraer_video_id(url: str) -> str:
        from urllib.parse import parse_qs, urlsplit
        import re as _re

        try:
            parsed = urlsplit((url or "").strip())
        except ValueError as exc:
            raise ValidationError("La URL del video no es válida.") from exc
        host = (parsed.hostname or "").lower()
        if parsed.scheme != "https" or parsed.username or parsed.password:
            raise ValidationError("La URL del video debe ser HTTPS sin credenciales.")
        if host in {"youtu.be", "www.youtu.be"}:
            candidate = parsed.path.strip("/").split("/")[0]
        elif host in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
            if parsed.path.startswith("/watch"):
                candidate = (parse_qs(parsed.query).get("v") or [""])[0]
            elif parsed.path.startswith("/shorts/") or parsed.path.startswith("/embed/"):
                parts = parsed.path.strip("/").split("/")
                candidate = parts[1] if len(parts) > 1 else ""
            else:
                candidate = ""
        else:
            raise ValidationError("Solo se admiten enlaces de YouTube.")
        if not _re.fullmatch(r"[A-Za-z0-9_-]{11}", candidate or ""):
            raise ValidationError("La URL no contiene un identificador de YouTube válido.")
        return candidate

    def clean(self) -> None:
        super().clean()
        if not (self.titulo or "").strip():
            raise ValidationError({"titulo": "El recurso necesita un título verificable."})
        if not (self.canal or "").strip():
            raise ValidationError({"canal": "Indica el canal o creador del video."})
        if not (self.objetivo_aprendizaje or "").strip():
            raise ValidationError(
                {"objetivo_aprendizaje": "Relaciona el video con un objetivo de la lección."}
            )
        if self.idioma != "es":
            raise ValidationError({"idioma": "Solo se admiten videos con audio en español."})
        if self.duracion_segundos is not None and self.duracion_segundos <= 0:
            raise ValidationError({"duracion_segundos": "La duración debe ser positiva."})
        if self.estado_revision == "aprobado" and not self.verificado_en:
            raise ValidationError(
                {"verificado_en": "Un recurso aprobado exige fecha de verificación."}
            )
        if self.estado_revision == "aprobado" and not self.disponible:
            raise ValidationError(
                {"disponible": "Un recurso aprobado debe tener un enlace disponible."}
            )
        if self.estado_pedagogico == "aprobado":
            if self.estado_revision != "aprobado":
                raise ValidationError(
                    {
                        "estado_pedagogico": (
                            "No se puede aprobar pedagógicamente un video cuyo "
                            "enlace y metadatos no han sido verificados."
                        )
                    }
                )
            if not self.revisado_pedagogicamente_en or not self.notas_pedagogicas.strip():
                raise ValidationError(
                    {
                        "estado_pedagogico": (
                            "La aprobación pedagógica exige fecha y notas de revisión."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.video_id = self.extraer_video_id(self.url)
        self.url = f"https://www.youtube.com/watch?v={self.video_id}"
        self.full_clean()
        return super().save(*args, **kwargs)

    @property
    def publicado(self) -> bool:
        return self.estado_revision == "aprobado" and self.disponible

    @property
    def revision_pedagogica_aprobada(self) -> bool:
        return self.estado_pedagogico == "aprobado"

    @property
    def duracion_legible(self) -> str:
        if not self.duracion_segundos:
            return "Duración no verificada"
        minutos, segundos = divmod(int(self.duracion_segundos), 60)
        return f"{minutos}:{segundos:02d} min"


class RutaAprendizajeQuerySet(models.QuerySet):
    """Protege el historial de rutas también frente a operaciones masivas."""

    def update(self, **kwargs):
        raise ValidationError("Las rutas se modifican mediante save() y transiciones validadas, no con update().")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("No se permiten actualizaciones masivas de rutas.")
    
    def bulk_create(self, objs, **kwargs):
        objs = list(objs)
        for obj in objs:
            obj.full_clean()
        return super().bulk_create(objs, **kwargs)

    def delete(self):
        if self.filter(models.Q(estado="publicada") | models.Q(versiones__isnull=False)).exists():
            raise ValidationError("No se puede eliminar una ruta publicada o con versiones.")
        return super().delete()


class VersionRutaQuerySet(models.QuerySet):
    """Impide saltarse la inmutabilidad de versiones publicadas con SQL masivo."""

    def update(self, **kwargs):
        raise ValidationError("Las versiones solo cambian mediante publicar_version_ruta().")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("No se permiten actualizaciones masivas de versiones.")

    def bulk_create(self, objs, **kwargs):
        objs = list(objs)
        for obj in objs:
            if obj.estado != "borrador":
                raise ValidationError("Las versiones se crean como borrador y se publican mediante el servicio.")
            obj.full_clean()
        return super().bulk_create(objs, **kwargs)

    def delete(self):
        with transaction.atomic():
            ids = list(self.values_list("pk", flat=True))
            versiones = list(
                VersionRuta.objects.select_for_update()
                .filter(pk__in=ids)
                .order_by("pk")
            )
            if any(version.estado == "publicada" for version in versiones):
                raise ValidationError("No se puede eliminar una versión publicada.")
            if any(version.inscripciones.exists() for version in versiones):
                raise ValidationError("No se puede eliminar una versión con matrículas.")
            if any(version.pasos.exists() for version in versiones):
                raise ValidationError("Elimina primero los pasos de una versión que siga en borrador.")
            return super().delete()


class PasoRutaQuerySet(models.QuerySet):
    """Protege la composición curricular congelada de una versión publicada."""

    def update(self, **kwargs):
        raise ValidationError("Los pasos se modifican mediante save() en versiones borrador.")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("No se permiten actualizaciones masivas de pasos curriculares.")

    def bulk_create(self, objs, **kwargs):
        objs = list(objs)
        with transaction.atomic():
            version_ids = sorted({obj.version_id for obj in objs if obj.version_id})
            versiones = list(
                VersionRuta.objects.select_for_update()
                .filter(pk__in=version_ids)
                .order_by("pk")
            )
            if any(version.estado == "publicada" for version in versiones):
                raise ValidationError("No se pueden añadir pasos a una versión publicada.")
            for obj in objs:
                obj.full_clean()
            return super().bulk_create(objs, **kwargs)

    def delete(self):
        with transaction.atomic():
            version_ids = list(self.values_list("version_id", flat=True).distinct())
            versiones = list(
                VersionRuta.objects.select_for_update()
                .filter(pk__in=version_ids)
                .order_by("pk")
            )
            if any(version.estado == "publicada" for version in versiones):
                raise ValidationError("No se pueden eliminar pasos de versiones publicadas.")
            return super().delete()


class InscripcionRutaQuerySet(models.QuerySet):
    """Permite solo el cambio masivo de ruta principal usado por el servicio."""

    CAMPOS_ACTUALIZABLES = {"principal", "actualizada_en"}

    def update(self, **kwargs):
        if not set(kwargs).issubset(self.CAMPOS_ACTUALIZABLES):
            raise ValidationError("El estado y la versión de una matrícula solo cambian mediante servicios.")
        if kwargs.get("principal") is True:
            raise ValidationError("La ruta principal se selecciona mediante establecer_ruta_principal().")
        return super().update(**kwargs)

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("Las matrículas se actualizan mediante servicios transaccionales.")

    def bulk_create(self, objs, **kwargs):
        raise ValidationError("Las matrículas se crean mediante inscribir_en_ruta().")

    def delete(self):
        raise ValidationError("Las matrículas forman parte del historial académico y no se eliminan en bloque.")


class RutaAprendizaje(models.Model):
    """Ruta profesional o curso independiente que compone recursos académicos canónicos."""

    objects = RutaAprendizajeQuerySet.as_manager()

    TIPOS = [
        ("especializacion", "Especialización"),
        ("curso", "Curso independiente"),
    ]
    ESTADOS = [
        ("borrador", "Borrador"),
        ("planificada", "Planificada"),
        ("publicada", "Publicada"),
        ("archivada", "Archivada"),
    ]
    NIVELES = [
        ("inicial", "Inicial"),
        ("intermedio", "Intermedio"),
        ("avanzado", "Avanzado"),
        ("mixto", "Progresivo"),
    ]

    slug = models.SlugField(max_length=100, unique=True)
    titulo = models.CharField(max_length=180)
    resumen = models.CharField(max_length=320)
    descripcion = models.TextField(blank=True)
    objetivo = models.TextField()
    tipo = models.CharField(max_length=20, choices=TIPOS, default="especializacion")
    estado = models.CharField(max_length=16, choices=ESTADOS, default="planificada")
    nivel = models.CharField(max_length=16, choices=NIVELES, default="inicial")
    roadmap = models.ForeignKey(
        Roadmap,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="rutas_aprendizaje",
    )
    version_activa = models.ForeignKey(
        "VersionRuta",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "ruta de aprendizaje"
        verbose_name_plural = "rutas de aprendizaje"
        ordering = ["titulo"]

    def clean(self):
        super().clean()
        if self.estado == "publicada" and not self.version_activa_id:
            raise ValidationError(
                {"version_activa": "Una ruta publicada debe tener una versión activa."}
            )
        if self.version_activa_id:
            version = VersionRuta.objects.filter(pk=self.version_activa_id).first()
            if version is None or version.ruta_id != self.pk:
                raise ValidationError(
                    {"version_activa": "La versión activa debe pertenecer a esta ruta."}
                )
            if version.estado != "publicada":
                raise ValidationError(
                    {"version_activa": "La versión activa debe estar publicada."}
                )

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.pk:
                anterior = type(self).objects.select_for_update().filter(pk=self.pk).first()
                if (
                    anterior is not None
                    and anterior.estado == "publicada"
                    and self.version_activa_id != anterior.version_activa_id
                    and not getattr(self, "_publicacion_validada", False)
                ):
                    if self.version_activa_id is None:
                        # Un objeto cargado antes de publicar puede estar obsoleto.
                        # Nunca debe borrar accidentalmente el puntero activo.
                        self.version_activa_id = anterior.version_activa_id
                    else:
                        raise ValidationError(
                            "La versión activa de una ruta publicada solo cambia mediante el servicio de publicación."
                        )
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        with transaction.atomic():
            type(self).objects.select_for_update().get(pk=self.pk)
            if self.versiones.exists():
                raise ValidationError(
                    "No se puede eliminar una ruta que tenga versiones; conserva su historial."
                )
            return super().delete(*args, **kwargs)

    def __str__(self):
        return self.titulo


class VersionRuta(models.Model):
    """Composición versionada e inmutable una vez publicada."""

    objects = VersionRutaQuerySet.as_manager()

    ESTADOS = [
        ("borrador", "Borrador"),
        ("publicada", "Publicada"),
    ]

    ruta = models.ForeignKey(
        RutaAprendizaje, on_delete=models.PROTECT, related_name="versiones"
    )
    numero = models.PositiveSmallIntegerField()
    estado = models.CharField(max_length=12, choices=ESTADOS, default="borrador")
    notas_cambio = models.TextField(blank=True)
    creada_en = models.DateTimeField(auto_now_add=True)
    publicada_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "versión de ruta"
        verbose_name_plural = "versiones de ruta"
        ordering = ["ruta", "-numero"]
        constraints = [
            models.UniqueConstraint(
                fields=["ruta", "numero"], name="version_ruta_numero_unico"
            )
        ]

    def clean(self):
        super().clean()
        if self.estado == "publicada" and not self.publicada_en:
            raise ValidationError(
                {"publicada_en": "Una versión publicada necesita fecha de publicación."}
            )

    def save(self, *args, **kwargs):
        with transaction.atomic():
            anterior = (
                type(self).objects.select_for_update().filter(pk=self.pk).first()
                if self.pk else None
            )
            if self.estado == "publicada" and (
                anterior is None or anterior.estado != "publicada"
            ) and not getattr(self, "_publicacion_validada", False):
                raise ValidationError(
                    "Las versiones solo se publican mediante publicar_version_ruta()."
                )
            if anterior is not None and anterior.estado == "publicada" and (
                self.ruta_id != anterior.ruta_id
                or self.numero != anterior.numero
                or self.notas_cambio != anterior.notas_cambio
                or self.publicada_en != anterior.publicada_en
                or self.estado != anterior.estado
            ):
                raise ValidationError(
                    "Una versión publicada es inmutable; crea una versión nueva."
                )
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        with transaction.atomic():
            version = VersionRuta.objects.select_for_update().get(pk=self.pk)
            if version.estado == "publicada" or version.inscripciones.exists() or version.pasos.exists():
                raise ValidationError(
                    "No se puede eliminar una versión publicada, con matrículas o con pasos."
                )
            return super().delete(*args, **kwargs)

    def __str__(self):
        return f"{self.ruta.slug} v{self.numero}"


class PasoRuta(models.Model):
    """Referencia ordenada a exactamente un recurso académico existente."""

    objects = PasoRutaQuerySet.as_manager()

    version = models.ForeignKey(
        VersionRuta, on_delete=models.PROTECT, related_name="pasos"
    )
    orden = models.PositiveSmallIntegerField()
    titulo_contextual = models.CharField(max_length=180, blank=True)
    objetivo = models.TextField(blank=True)
    obligatorio = models.BooleanField(default=True)
    etapa = models.ForeignKey(
        Etapa, on_delete=models.PROTECT, null=True, blank=True, related_name="pasos_ruta"
    )
    modulo = models.ForeignKey(
        Modulo, on_delete=models.PROTECT, null=True, blank=True, related_name="pasos_ruta"
    )
    leccion = models.ForeignKey(
        Leccion, on_delete=models.PROTECT, null=True, blank=True, related_name="pasos_ruta"
    )

    class Meta:
        verbose_name = "paso de ruta"
        verbose_name_plural = "pasos de ruta"
        ordering = ["orden", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["version", "orden"], name="paso_ruta_orden_unico"
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(etapa__isnull=False, modulo__isnull=True, leccion__isnull=True)
                    | models.Q(etapa__isnull=True, modulo__isnull=False, leccion__isnull=True)
                    | models.Q(etapa__isnull=True, modulo__isnull=True, leccion__isnull=False)
                ),
                name="paso_ruta_exactamente_un_recurso",
            ),
            models.UniqueConstraint(
                fields=["version", "etapa"],
                condition=models.Q(etapa__isnull=False),
                name="paso_ruta_etapa_sin_duplicar",
            ),
            models.UniqueConstraint(
                fields=["version", "modulo"],
                condition=models.Q(modulo__isnull=False),
                name="paso_ruta_modulo_sin_duplicar",
            ),
            models.UniqueConstraint(
                fields=["version", "leccion"],
                condition=models.Q(leccion__isnull=False),
                name="paso_ruta_leccion_sin_duplicar",
            ),
        ]

    def clean(self):
        super().clean()
        destinos = [self.etapa_id, self.modulo_id, self.leccion_id]
        if sum(value is not None for value in destinos) != 1:
            raise ValidationError(
                "Cada paso debe referenciar exactamente una etapa, módulo o lección."
            )
        if not self.version_id:
            return
        ruta = self.version.ruta
        if ruta.roadmap_id:
            roadmap_id = None
            if self.etapa_id:
                roadmap_id = self.etapa.roadmap_id
            elif self.modulo_id:
                roadmap_id = self.modulo.etapa.roadmap_id
            elif self.leccion_id:
                roadmap_id = self.leccion.modulo.etapa.roadmap_id
            if roadmap_id != ruta.roadmap_id:
                raise ValidationError(
                    "El recurso del paso debe pertenecer al roadmap asociado a la ruta."
                )

    def save(self, *args, **kwargs):
        with transaction.atomic():
            version_ids = {self.version_id} if self.version_id else set()
            if self.pk:
                version_anterior = type(self).objects.filter(pk=self.pk).values_list(
                    "version_id", flat=True
                ).first()
                if version_anterior:
                    version_ids.add(version_anterior)
            versiones = list(
                VersionRuta.objects.select_for_update()
                .filter(pk__in=version_ids)
                .order_by("pk")
            )
            if any(version.estado == "publicada" for version in versiones):
                raise ValidationError(
                    "Los pasos de una versión publicada no se pueden modificar; crea una nueva versión."
                )
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        with transaction.atomic():
            if self.version_id:
                version = VersionRuta.objects.select_for_update().get(pk=self.version_id)
                if version.estado == "publicada":
                    raise ValidationError(
                        "Los pasos de una versión publicada no se pueden eliminar; crea una nueva versión."
                    )
            return super().delete(*args, **kwargs)

    def __str__(self):
        recurso = self.etapa or self.modulo or self.leccion
        return f"{self.version} · {self.orden}. {recurso}"


class InscripcionRuta(models.Model):
    """Matrícula del usuario en una versión publicada de una ruta."""

    objects = InscripcionRutaQuerySet.as_manager()

    ESTADOS = [
        ("activa", "Activa"),
        ("pausada", "Pausada"),
        ("completada", "Completada"),
        ("abandonada", "Abandonada"),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="inscripciones_rutas",
    )
    version = models.ForeignKey(
        VersionRuta, on_delete=models.PROTECT, related_name="inscripciones"
    )
    estado = models.CharField(max_length=12, choices=ESTADOS, default="activa")
    principal = models.BooleanField(default=False)
    inscrita_en = models.DateTimeField(auto_now_add=True)
    actualizada_en = models.DateTimeField(auto_now=True)
    completada_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "inscripción a ruta"
        verbose_name_plural = "inscripciones a rutas"
        ordering = ["-principal", "-actualizada_en"]
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "version"], name="inscripcion_usuario_version_unica"
            ),
            models.UniqueConstraint(
                fields=["usuario"],
                condition=models.Q(principal=True, estado="activa"),
                name="inscripcion_una_ruta_principal_activa",
            ),
            models.CheckConstraint(
                condition=models.Q(principal=False) | models.Q(estado="activa"),
                name="inscripcion_principal_debe_estar_activa",
            ),
        ]

    def clean(self):
        super().clean()
        if self.version_id and not VersionRuta.objects.filter(
            pk=self.version_id, estado="publicada"
        ).exists():
            raise ValidationError(
                {"version": "Solo se puede matricular en una versión publicada."}
            )
        if self.principal and self.estado != "activa":
            raise ValidationError(
                {"principal": "Solo una inscripción activa puede ser la ruta principal."}
            )
        if self.estado == "completada" and not self.completada_en:
            raise ValidationError(
                {"completada_en": "Una matrícula completada necesita fecha de finalización."}
            )
        if self.estado != "completada" and self.completada_en:
            raise ValidationError(
                {"completada_en": "Solo una matrícula completada puede tener fecha de finalización."}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Las matrículas forman parte del historial académico y no se pueden eliminar."
        )

    def __str__(self):
        return f"{self.usuario} · {self.version} ({self.estado})"

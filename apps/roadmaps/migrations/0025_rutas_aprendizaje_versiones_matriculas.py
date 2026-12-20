# Generated manually for versioned learning paths.
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("roadmaps", "0024_resultado_evaluacion_idempotency"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="RutaAprendizaje",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slug", models.SlugField(max_length=100, unique=True)),
                ("titulo", models.CharField(max_length=180)),
                ("resumen", models.CharField(max_length=320)),
                ("descripcion", models.TextField(blank=True)),
                ("objetivo", models.TextField()),
                ("tipo", models.CharField(choices=[("especializacion", "Especialización"), ("curso", "Curso independiente")], default="especializacion", max_length=20)),
                ("estado", models.CharField(choices=[("borrador", "Borrador"), ("planificada", "Planificada"), ("publicada", "Publicada"), ("archivada", "Archivada")], default="planificada", max_length=16)),
                ("nivel", models.CharField(choices=[("inicial", "Inicial"), ("intermedio", "Intermedio"), ("avanzado", "Avanzado"), ("mixto", "Progresivo")], default="inicial", max_length=16)),
                ("creado_en", models.DateTimeField(auto_now_add=True)),
                ("actualizado_en", models.DateTimeField(auto_now=True)),
                ("roadmap", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="rutas_aprendizaje", to="roadmaps.roadmap")),
            ],
            options={
                "verbose_name": "ruta de aprendizaje",
                "verbose_name_plural": "rutas de aprendizaje",
                "ordering": ["titulo"],
            },
        ),
        migrations.CreateModel(
            name="VersionRuta",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("numero", models.PositiveSmallIntegerField()),
                ("estado", models.CharField(choices=[("borrador", "Borrador"), ("publicada", "Publicada")], default="borrador", max_length=12)),
                ("notas_cambio", models.TextField(blank=True)),
                ("creada_en", models.DateTimeField(auto_now_add=True)),
                ("publicada_en", models.DateTimeField(blank=True, null=True)),
                ("ruta", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="versiones", to="roadmaps.rutaaprendizaje")),
            ],
            options={
                "verbose_name": "versión de ruta",
                "verbose_name_plural": "versiones de ruta",
                "ordering": ["ruta", "-numero"],
            },
        ),
        migrations.AddField(
            model_name="rutaaprendizaje",
            name="version_activa",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="+", to="roadmaps.versionruta"),
        ),
        migrations.CreateModel(
            name="PasoRuta",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("orden", models.PositiveSmallIntegerField()),
                ("titulo_contextual", models.CharField(blank=True, max_length=180)),
                ("objetivo", models.TextField(blank=True)),
                ("obligatorio", models.BooleanField(default=True)),
                ("etapa", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="pasos_ruta", to="roadmaps.etapa")),
                ("modulo", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="pasos_ruta", to="roadmaps.modulo")),
                ("leccion", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="pasos_ruta", to="roadmaps.leccion")),
                ("version", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="pasos", to="roadmaps.versionruta")),
            ],
            options={
                "verbose_name": "paso de ruta",
                "verbose_name_plural": "pasos de ruta",
                "ordering": ["orden", "id"],
            },
        ),
        migrations.CreateModel(
            name="InscripcionRuta",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("estado", models.CharField(choices=[("activa", "Activa"), ("pausada", "Pausada"), ("completada", "Completada"), ("abandonada", "Abandonada")], default="activa", max_length=12)),
                ("principal", models.BooleanField(default=False)),
                ("inscrita_en", models.DateTimeField(auto_now_add=True)),
                ("actualizada_en", models.DateTimeField(auto_now=True)),
                ("completada_en", models.DateTimeField(blank=True, null=True)),
                ("usuario", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="inscripciones_rutas", to=settings.AUTH_USER_MODEL)),
                ("version", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="inscripciones", to="roadmaps.versionruta")),
            ],
            options={
                "verbose_name": "inscripción a ruta",
                "verbose_name_plural": "inscripciones a rutas",
                "ordering": ["-principal", "-actualizada_en"],
            },
        ),
        migrations.AddConstraint(
            model_name="versionruta",
            constraint=models.UniqueConstraint(fields=("ruta", "numero"), name="version_ruta_numero_unico"),
        ),
        migrations.AddConstraint(
            model_name="pasoruta",
            constraint=models.UniqueConstraint(fields=("version", "orden"), name="paso_ruta_orden_unico"),
        ),
        migrations.AddConstraint(
            model_name="pasoruta",
            constraint=models.CheckConstraint(
                condition=(
                    models.Q(("etapa__isnull", False), ("modulo__isnull", True), ("leccion__isnull", True))
                    | models.Q(("etapa__isnull", True), ("modulo__isnull", False), ("leccion__isnull", True))
                    | models.Q(("etapa__isnull", True), ("modulo__isnull", True), ("leccion__isnull", False))
                ),
                name="paso_ruta_exactamente_un_recurso",
            ),
        ),
        migrations.AddConstraint(
            model_name="pasoruta",
            constraint=models.UniqueConstraint(condition=models.Q(("etapa__isnull", False)), fields=("version", "etapa"), name="paso_ruta_etapa_sin_duplicar"),
        ),
        migrations.AddConstraint(
            model_name="pasoruta",
            constraint=models.UniqueConstraint(condition=models.Q(("modulo__isnull", False)), fields=("version", "modulo"), name="paso_ruta_modulo_sin_duplicar"),
        ),
        migrations.AddConstraint(
            model_name="pasoruta",
            constraint=models.UniqueConstraint(condition=models.Q(("leccion__isnull", False)), fields=("version", "leccion"), name="paso_ruta_leccion_sin_duplicar"),
        ),
        migrations.AddConstraint(
            model_name="inscripcionruta",
            constraint=models.UniqueConstraint(fields=("usuario", "version"), name="inscripcion_usuario_version_unica"),
        ),
        migrations.AddConstraint(
            model_name="inscripcionruta",
            constraint=models.UniqueConstraint(condition=models.Q(("principal", True), ("estado", "activa")), fields=("usuario",), name="inscripcion_una_ruta_principal_activa"),
        ),
        migrations.AddConstraint(
            model_name="inscripcionruta",
            constraint=models.CheckConstraint(condition=models.Q(("principal", False), ("estado", "activa"), _connector="OR"), name="inscripcion_principal_debe_estar_activa"),
        ),
    ]

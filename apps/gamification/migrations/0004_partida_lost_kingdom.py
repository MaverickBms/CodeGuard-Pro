# Generated for The Lost Kingdom vertical slice.

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("gamification", "0003_misiones_rachas"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="PartidaLostKingdom",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("version_estado", models.PositiveSmallIntegerField(default=1, verbose_name="versión del estado")),
                ("estado", models.JSONField(blank=True, default=dict, verbose_name="estado de la partida")),
                ("creada_en", models.DateTimeField(auto_now_add=True, verbose_name="creada en")),
                ("actualizado_en", models.DateTimeField(auto_now=True, verbose_name="actualizada en")),
                ("usuario", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="partida_lost_kingdom", to=settings.AUTH_USER_MODEL, verbose_name="usuario")),
            ],
            options={
                "verbose_name": "partida de The Lost Kingdom",
                "verbose_name_plural": "partidas de The Lost Kingdom",
            },
        ),
    ]

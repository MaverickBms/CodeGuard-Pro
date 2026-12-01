from django.conf import settings
from django.db import models


class AceptacionEtica(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="aceptaciones_eticas"
    )
    version_guia = models.CharField(max_length=20, default="1.0")
    aceptado_en = models.DateTimeField(auto_now_add=True)
    ip_local = models.CharField(max_length=64, blank=True, default="")

    class Meta:
        verbose_name = "aceptación ética"
        verbose_name_plural = "aceptaciones éticas"
        ordering = ["-aceptado_en"]

    def __str__(self):
        return f"{self.usuario} - {self.version_guia} - {self.aceptado_en:%Y-%m-%d}"

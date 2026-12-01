"""CodeGuard Pro URL configuration."""

from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from config.health import healthz

urlpatterns = [
    path("healthz/", healthz, name="healthz"),
    path("accounts/", include("apps.accounts.urls")),
    path("roadmaps/", include("apps.roadmaps.urls")),
    path("tutoria/", include("apps.tutoring.urls")),
    path("gamificacion/", include("apps.gamification.urls")),
    path("biblioteca/", include("apps.library.urls")),
    path("competencias/", include("apps.challenges.urls", namespace="competencies")),
    path("laboratorios/", include("apps.labs.urls", namespace="labs")),
    path("vigencia/", include("apps.vigencia.urls", namespace="vigencia")),
    path("etica/", include("apps.ethics.urls", namespace="ethics")),
    path("", include("apps.core.urls")),
]

# El admin solo se expone cuando está instalado (desarrollo). La aplicación
# empaquetada no lo incluye para reducir la superficie de ataque.
if "django.contrib.admin" in settings.INSTALLED_APPS:
    urlpatterns.insert(0, path("admin/", admin.site.urls))

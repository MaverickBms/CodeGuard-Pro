"""URLs del módulo de gamificación."""

from django.urls import path

from . import views

app_name = "gamification"

urlpatterns = [
    path("the-lost-kingdom/", views.lost_kingdom, name="lost_kingdom"),
    path("the-lost-kingdom/guardar/", views.guardar_lost_kingdom, name="guardar_lost_kingdom"),
    path("perfil/", views.perfil, name="perfil"),
    path("perfil/avatar/", views.guardar_avatar, name="guardar_avatar"),
]

from django.urls import path
from . import views

app_name = "ethics"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("aceptar/", views.aceptar, name="aceptar"),
]

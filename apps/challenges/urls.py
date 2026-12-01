from django.urls import path
from . import views

app_name = "competencies"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("nuevo/", views.crear, name="crear"),
    path("<int:pk>/", views.detalle, name="detalle"),
    path("<int:pk>/resultado/", views.registrar_resultado, name="registrar_resultado"),
]

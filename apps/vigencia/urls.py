from django.urls import path
from . import views

app_name = "vigencia"

urlpatterns = [
    path("", views.lista, name="lista"),
]

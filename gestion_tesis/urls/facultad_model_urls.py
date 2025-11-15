"""
URLs para las vistas del modelo Facultad
"""
from django.urls import path
from gestion_tesis.views.facultad_model_views import (
    FacultadListView,
    FacultadCreateView,
    FacultadUpdateView,
    FacultadDeleteView,
    FacultadDetailView,
)

app_name = "facultades"

urlpatterns = [
    path("", FacultadListView.as_view(), name="lista"),
    path("nuevo/", FacultadCreateView.as_view(), name="crear"),
    path("<int:pk>/editar/", FacultadUpdateView.as_view(), name="editar"),
    path("<int:pk>/eliminar/", FacultadDeleteView.as_view(), name="eliminar"),
    path("<int:pk>/", FacultadDetailView.as_view(), name="detalle"),
]

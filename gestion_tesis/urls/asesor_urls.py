from django.urls import path
from gestion_tesis.views.asesor_views import (
    crear_asesor_ajax,
    AsesorListView,
    AsesorCreateView,
    AsesorUpdateView,
    AsesorDeleteView,
    AsesorDetailView,
)

app_name = "asesores"

urlpatterns = [
    path("", AsesorListView.as_view(), name="lista"),
    path("nuevo/", AsesorCreateView.as_view(), name="crear"),
    path("<int:pk>/editar/", AsesorUpdateView.as_view(), name="editar"),
    path("<int:pk>/eliminar/", AsesorDeleteView.as_view(), name="eliminar"),
    path("<int:pk>/", AsesorDetailView.as_view(), name="detalle"),
    path("crear-ajax/", crear_asesor_ajax, name="crear_ajax"),
]

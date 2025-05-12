from django.urls import path
from gestion_tesis.views.autor_views import (
    AutorListView,
    AutorCreateView,
    AutorUpdateView,
    AutorDeleteView,
    AutorDetailView,
    crear_autor_ajax,
)

app_name = "autores"

urlpatterns = [
    path("", AutorListView.as_view(), name="lista"),
    path("nuevo/", AutorCreateView.as_view(), name="crear"),
    path("<int:pk>/editar/", AutorUpdateView.as_view(), name="editar"),
    path("<int:pk>/eliminar/", AutorDeleteView.as_view(), name="eliminar"),
    path("<int:pk>/", AutorDetailView.as_view(), name="detalle"),
    path("crear-ajax/", crear_autor_ajax, name="crear_ajax"),
]

from django.urls import path
from gestion_tesis.views.jurado_views import (
    crear_jurado_ajax,
    JuradoListView,
    JuradoCreateView,
    JuradoUpdateView,
    JuradoDeleteView,
    JuradoDetailView,
)

app_name = "jurados"

urlpatterns = [
    path("", JuradoListView.as_view(), name="lista"),
    path("nuevo/", JuradoCreateView.as_view(), name="crear"),
    path("<int:pk>/editar/", JuradoUpdateView.as_view(), name="editar"),
    path("<int:pk>/eliminar/", JuradoDeleteView.as_view(), name="eliminar"),
    path("<int:pk>/", JuradoDetailView.as_view(), name="detalle"),
    path("crear-ajax/", crear_jurado_ajax, name="crear_ajax"),
]

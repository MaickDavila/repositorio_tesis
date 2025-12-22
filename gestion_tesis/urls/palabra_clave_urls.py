from django.urls import path
from gestion_tesis.views.palabra_clave_views import (
    PalabraClaveListView,
    PalabraClaveCreateView,
    PalabraClaveUpdateView,
)

app_name = "palabras_clave"

urlpatterns = [
    path("", PalabraClaveListView.as_view(), name="lista"),
    path("nuevo/", PalabraClaveCreateView.as_view(), name="crear"),
    path("<int:pk>/editar/", PalabraClaveUpdateView.as_view(), name="editar"),
]

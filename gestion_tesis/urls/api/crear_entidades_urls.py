from django.urls import path
from gestion_tesis.views.api.crear_entidades_views import (
    crear_facultad,
    crear_tipo_tesis,
    crear_autor,
    crear_asesor,
    crear_jurado,
    crear_palabra_clave,
)

urlpatterns = [
    path("facultades/crear/", crear_facultad, name="crear_facultad"),
    path("tipos-tesis/crear/", crear_tipo_tesis, name="crear_tipo_tesis"),
    path("autores/crear/", crear_autor, name="crear_autor"),
    path("asesores/crear/", crear_asesor, name="crear_asesor"),
    path("jurados/crear/", crear_jurado, name="crear_jurado"),
    path("palabras-clave/crear/", crear_palabra_clave, name="crear_palabra_clave"),
]

"""
URL configuration for repositorio_tesis project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from gestion_tesis.views.auth_views import HomeView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", HomeView.as_view(), name="home"),
    path("auth/", include("gestion_tesis.urls.auth_urls")),
    path("api/", include("gestion_tesis.urls.api_urls")),
    path("autores/", include("gestion_tesis.urls.autor_urls")),
    path("facultades/", include("gestion_tesis.urls.facultad_model_urls")),
    path("carreras/", include("gestion_tesis.urls.carrera_urls")),
    path("disciplinas/", include("gestion_tesis.urls.disciplina_urls")),
    path("tesis/", include("gestion_tesis.urls.tesis_urls")),
    path("asesores/", include("gestion_tesis.urls.asesor_urls")),
    path("jurados/", include("gestion_tesis.urls.jurado_urls")),
    path("palabras-clave/", include("gestion_tesis.urls.palabra_clave_urls")),
    path("exportacion/", include("gestion_tesis.urls.exportacion_urls")),
    path("facultad/", include("gestion_tesis.urls.facultad_urls")),
    path("facultad/solicitudes/", include("gestion_tesis.urls.solicitud_urls")),
    path("solicitudes/", include("gestion_tesis.urls.admin_solicitud_urls")),
    path("recepcion/", include("gestion_tesis.urls.recepcion_urls")),
    path("usuarios/", include("gestion_tesis.urls.user_urls")),
]

# Configuración para servir archivos estáticos y media durante desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL,
                          document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)

# Configuración para django-browser-reload
if settings.DEBUG and settings.HOT_RELOAD:
    urlpatterns.append(
        path("__reload__/", include("django_browser_reload.urls")))

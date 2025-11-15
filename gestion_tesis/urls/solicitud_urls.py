"""
URLs para las vistas de solicitudes de tesis
"""
from django.urls import path
from gestion_tesis.views.solicitud_views import (
    SolicitudListView,
    SolicitudDetailView,
    SolicitudCreateView,
    SolicitudUpdateView,
    SolicitudDeleteView,
)

app_name = 'solicitudes'

urlpatterns = [
    path('', SolicitudListView.as_view(), name='lista'),
    path('crear/', SolicitudCreateView.as_view(), name='crear'),
    path('<int:pk>/', SolicitudDetailView.as_view(), name='detalle'),
    path('<int:pk>/editar/', SolicitudUpdateView.as_view(), name='editar'),
    path('<int:pk>/eliminar/', SolicitudDeleteView.as_view(), name='eliminar'),
]


"""
URLs para las vistas de administración de solicitudes de tesis
"""
from django.urls import path
from gestion_tesis.views.admin_solicitud_views import (
    AdminSolicitudListView,
    AdminSolicitudDetailView,
    CambiarEstadoSolicitudView,
    CrearObservacionSolicitudView,
    ResolverObservacionSolicitudView,
    CambiarEstadoSolicitudAjaxView,
)

app_name = 'admin_solicitudes'

urlpatterns = [
    path('', AdminSolicitudListView.as_view(), name='lista'),
    path('<int:pk>/', AdminSolicitudDetailView.as_view(), name='detalle'),
    path('<int:pk>/cambiar-estado/',
         CambiarEstadoSolicitudView.as_view(), name='cambiar_estado'),
    path('<int:pk>/cambiar-estado-ajax/',
         CambiarEstadoSolicitudAjaxView.as_view(), name='cambiar_estado_ajax'),
    path('<int:pk>/crear-observacion/',
         CrearObservacionSolicitudView.as_view(), name='crear_observacion'),
    path('<int:pk>/resolver-observacion/<int:observacion_id>/',
         ResolverObservacionSolicitudView.as_view(), name='resolver_observacion'),
]

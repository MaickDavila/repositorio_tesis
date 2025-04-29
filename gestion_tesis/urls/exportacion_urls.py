from django.urls import path
from gestion_tesis.views.exportacion_views import (
    ExportacionTesisView,
    ExportacionListView,
    ExportarTesisPendientesView,
    ExportacionDescargarView,
    ExportacionDetalleView
)

app_name = 'exportacion'

urlpatterns = [
    path('', ExportacionListView.as_view(), name='lista'),
    path('nueva/', ExportacionTesisView.as_view(), name='crear'),
    path('exportar-pendientes/', ExportarTesisPendientesView.as_view(), name='exportar_pendientes'),
    path('<int:pk>/descargar/', ExportacionDescargarView.as_view(), name='descargar'),
    path('<int:pk>/detalle/', ExportacionDetalleView.as_view(), name='detalle'),
] 
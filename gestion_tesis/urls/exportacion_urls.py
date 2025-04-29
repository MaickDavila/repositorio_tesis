from django.urls import path
from gestion_tesis.views.exportacion_views import (
    ExportacionTesisView,
    ExportacionListView,
    ExportarTesisPendientesView
)

app_name = 'exportacion'

urlpatterns = [
    path('', ExportacionListView.as_view(), name='lista'),
    path('nueva/', ExportacionTesisView.as_view(), name='crear'),
    path('exportar-pendientes/', ExportarTesisPendientesView.as_view(), name='exportar_pendientes'),
] 
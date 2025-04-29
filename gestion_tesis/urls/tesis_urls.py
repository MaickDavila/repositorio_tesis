from django.urls import path
from gestion_tesis.views.tesis_views import (
    TesisListView,
    TesisCreateView,
    TesisUpdateView,
    TesisDetailView,
    TesisDeleteView,
    TesisEstadisticasView
)

app_name = 'tesis'

urlpatterns = [
    path('', TesisListView.as_view(), name='lista'),
    path('crear/', TesisCreateView.as_view(), name='crear'),
    path('<int:pk>/', TesisDetailView.as_view(), name='detalle'),
    path('<int:pk>/editar/', TesisUpdateView.as_view(), name='editar'),
    path('<int:pk>/eliminar/', TesisDeleteView.as_view(), name='eliminar'),
    path('estadisticas/', TesisEstadisticasView.as_view(), name='estadisticas'),
]
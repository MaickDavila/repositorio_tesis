from django.urls import path
from gestion_tesis.views.tesis_views import (
    TesisListView,
    TesisCreateView,
    TesisUpdateView,
    TesisDetailView,
    TesisDeleteView,
    TesisEstadisticasView
)
from gestion_tesis.views.tesis_estado_views import (
    CambiarEstadoTesisView,
    CrearObservacionTesisView,
    ResolverObservacionView,
    CambiarEstadoTesisAjaxView
)
from gestion_tesis.views.tesis_publico_views import ConsultaTesisPublicaView

app_name = 'tesis'

urlpatterns = [
    path('', TesisListView.as_view(), name='lista'),
    path('crear/', TesisCreateView.as_view(), name='crear'),
    path('<int:pk>/', TesisDetailView.as_view(), name='detalle'),
    path('<int:pk>/editar/', TesisUpdateView.as_view(), name='editar'),
    path('<int:pk>/eliminar/', TesisDeleteView.as_view(), name='eliminar'),
    path('estadisticas/', TesisEstadisticasView.as_view(), name='estadisticas'),
    # URLs para gestión de estado
    path('<int:pk>/cambiar-estado/',
         CambiarEstadoTesisView.as_view(), name='cambiar_estado'),
    path('<int:pk>/cambiar-estado-ajax/',
         CambiarEstadoTesisAjaxView.as_view(), name='cambiar_estado_ajax'),
    path('<int:pk>/crear-observacion/',
         CrearObservacionTesisView.as_view(), name='crear_observacion'),
    path(
        'observacion/<int:observacion_id>/resolver/',
        ResolverObservacionView.as_view(),
        name='resolver_observacion'
    ),
    # URL pública para consulta de estado de tesis por DNI
    path(
        'consulta-publica/',
        ConsultaTesisPublicaView.as_view(),
        name='consulta_publica'
    ),
]

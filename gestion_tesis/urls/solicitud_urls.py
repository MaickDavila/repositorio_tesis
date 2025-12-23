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
from gestion_tesis.views.solicitud_wizard_views import (
    SolicitudWizardPaso1View,
    SolicitudWizardPaso2View,
    SolicitudWizardPaso3View,
    SolicitudWizardExtraerMetadatosView,
    SolicitudWizardVerDocumentoView,
    SolicitudWizardLimpiarView,
)

app_name = 'solicitudes'

urlpatterns = [
    path('', SolicitudListView.as_view(), name='lista'),
    path('crear/', SolicitudWizardPaso1View.as_view(),
         name='crear'),  # Cambiado a wizard
    path('crear-antigua/', SolicitudCreateView.as_view(),
         name='crear_antigua'),  # Mantener por compatibilidad
    path('wizard/paso1/', SolicitudWizardPaso1View.as_view(), name='wizard_paso1'),
    path('wizard/paso2/', SolicitudWizardPaso2View.as_view(), name='wizard_paso2'),
    path('wizard/paso3/', SolicitudWizardPaso3View.as_view(), name='wizard_paso3'),
    path('wizard/extraer-metadatos/', SolicitudWizardExtraerMetadatosView.as_view(),
         name='wizard_extraer_metadatos'),
    path('wizard/ver-documento/', SolicitudWizardVerDocumentoView.as_view(),
         name='wizard_ver_documento'),
    path('wizard/limpiar/', SolicitudWizardLimpiarView.as_view(),
         name='wizard_limpiar'),
    path('<int:pk>/', SolicitudDetailView.as_view(), name='detalle'),
    path('<int:pk>/editar/', SolicitudUpdateView.as_view(), name='editar'),
    path('<int:pk>/eliminar/', SolicitudDeleteView.as_view(), name='eliminar'),
]

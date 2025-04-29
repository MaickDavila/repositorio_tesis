from django.urls import path
from gestion_tesis.views.facultad_views import (
    FacultadListView, FacultadCreateView, FacultadUpdateView,
    FacultadDeleteView, FacultadDetailView
)

app_name = 'facultades'

urlpatterns = [
    path('', FacultadListView.as_view(), name='lista'),
    path('crear/', FacultadCreateView.as_view(), name='crear'),
    path('editar/<int:pk>/', FacultadUpdateView.as_view(), name='editar'),
    path('eliminar/<int:pk>/', FacultadDeleteView.as_view(), name='eliminar'),
    path('detalle/<int:pk>/', FacultadDetailView.as_view(), name='detalle'),
]
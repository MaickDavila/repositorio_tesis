"""
URLs para las vistas del rol de facultad
"""
from django.urls import path
from gestion_tesis.views.facultad_views import FacultadDashboardView

app_name = 'facultad'

urlpatterns = [
    path('dashboard/', FacultadDashboardView.as_view(), name='dashboard'),
]

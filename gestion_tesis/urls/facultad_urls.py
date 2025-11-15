"""
URLs para las vistas del rol de facultad
"""
from django.urls import path
from gestion_tesis.views.facultad_views import FacultadDashboardView, FacultadProfileView

app_name = 'facultad'

urlpatterns = [
    path('dashboard/', FacultadDashboardView.as_view(), name='dashboard'),
    path('perfil/', FacultadProfileView.as_view(), name='profile'),
]

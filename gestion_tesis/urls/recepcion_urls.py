from django.urls import path
from gestion_tesis.views.recepcion_views import RecepcionDashboardView

app_name = 'recepcion'

urlpatterns = [
    path('dashboard/', RecepcionDashboardView.as_view(), name='dashboard'),
]

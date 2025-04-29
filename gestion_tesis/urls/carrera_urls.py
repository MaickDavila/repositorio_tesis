from django.urls import path
from gestion_tesis.views.carrera_views import (
    CarreraListView,
    CarreraDetailView, 
    CarreraCreateView, 
    CarreraUpdateView, 
    CarreraDeleteView
)

app_name = 'carreras'

urlpatterns = [
    path('', CarreraListView.as_view(), name='lista'),
    path('<int:pk>/', CarreraDetailView.as_view(), name='detalle'),
    path('crear/', CarreraCreateView.as_view(), name='crear'),
    path('<int:pk>/editar/', CarreraUpdateView.as_view(), name='editar'),
    path('eliminar/<int:pk>/', CarreraDeleteView.as_view(), name='eliminar'),
]
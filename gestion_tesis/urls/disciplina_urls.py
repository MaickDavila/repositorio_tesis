from django.urls import path
from gestion_tesis.views.disciplina_views import (
    DisciplinaListView,
    DisciplinaDetailView, 
    DisciplinaCreateView, 
    DisciplinaUpdateView, 
    DisciplinaDeleteView
)

app_name = 'disciplinas'

urlpatterns = [
    path('', DisciplinaListView.as_view(), name='lista'),
    path('<int:pk>/', DisciplinaDetailView.as_view(), name='detalle'),
    path('crear/', DisciplinaCreateView.as_view(), name='crear'),
    path('<int:pk>/editar/', DisciplinaUpdateView.as_view(), name='editar'),
    path('eliminar/<int:pk>/', DisciplinaDeleteView.as_view(), name='eliminar'),
]
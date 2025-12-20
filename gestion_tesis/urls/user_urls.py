from django.urls import path
from ..views.user_views import UserListView, UserCreateView, UserUpdateView, UserDeleteView

app_name = 'usuarios'

urlpatterns = [
    path('lista/', UserListView.as_view(), name='lista'),
    path('crear/', UserCreateView.as_view(), name='crear'),
    path('editar/<int:pk>/', UserUpdateView.as_view(), name='editar'),
    path('eliminar/<int:pk>/', UserDeleteView.as_view(), name='eliminar'),
]

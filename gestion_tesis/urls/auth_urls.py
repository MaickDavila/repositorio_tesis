from django.urls import path
from gestion_tesis.views import CustomLoginView, CustomLogoutView
from gestion_tesis.views.profile_views import ProfileView

app_name = 'auth'

urlpatterns = [
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    path('perfil/', ProfileView.as_view(), name='profile'),
]
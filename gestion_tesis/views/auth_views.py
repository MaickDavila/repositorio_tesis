from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from django.urls import reverse_lazy
from django.db.models import Count

from gestion_tesis.forms import LoginForm
from gestion_tesis.mixins import BaseMixin
from gestion_tesis.models import (
    Tesis, Autor, Facultad, Carrera, Disciplina, SolicitudTesis
)
from gestion_tesis.utils.role_utils import is_admin, is_facultad, get_user_role


class CustomLoginView(View):
    """
    Vista personalizada para el login de usuarios.
    No utiliza las vistas basadas en clase de autenticación de Django.
    """
    template_name = 'auth/login.html'

    def get(self, request):
        # Si el usuario ya está autenticado, redirigir según su rol
        if request.user.is_authenticated:
            role = get_user_role(request.user)
            if role == 'facultad':
                return redirect('facultad:dashboard')
            elif role == 'recepcion':
                return redirect('recepcion:dashboard')
            return redirect('home')

        form = LoginForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = LoginForm(data=request.POST)

        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')

            # Autenticar al usuario
            user = authenticate(username=username, password=password)

            if user is not None:
                # Iniciar sesión
                login(request, user)
                messages.success(
                    request, f'¡Bienvenido al Repositorio de Tesis, {username}!')

                # Redirigir según el rol del usuario
                role = get_user_role(user)
                if role == 'facultad':
                    return redirect('facultad:dashboard')
                elif role == 'recepcion':
                    return redirect('recepcion:dashboard')
                return redirect('home')
            else:
                messages.error(
                    request, 'Credenciales inválidas. Por favor, verifica tu usuario y contraseña.')
        else:
            messages.error(
                request, 'Por favor, corrige los errores en el formulario.')

        return render(request, self.template_name, {'form': form})


class CustomLogoutView(View):
    """
    Vista personalizada para cerrar sesión.
    """

    def get(self, request):
        # Redirigir a post para evitar problemas con GET
        return redirect('home')

    def post(self, request):
        username = request.user.username
        logout(request)
        messages.info(
            request, f'Has cerrado sesión exitosamente. ¡Hasta pronto, {username}!')
        return redirect('auth:login')


class HomeView(BaseMixin, TemplateView):
    """
    Vista principal del repositorio de tesis.
    Requiere autenticación para acceder.
    Muestra estadísticas y datos reales del sistema.
    """
    template_name = 'home.html'

    breadcrumbs = [
        {'title': 'Inicio', 'url': None, 'icon': 'fa-home'}
    ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Estadísticas principales para el dashboard
        context['stats'] = {
            'tesis_total': Tesis.objects.count(),
            'tesis_aprobadas': Tesis.objects.filter(estado='aprobada').count(),
            'tesis_pendientes': Tesis.objects.filter(estado='pendiente').count(),
            'solicitudes_total': SolicitudTesis.objects.count(),
            'solicitudes_pendientes': SolicitudTesis.objects.filter(
                estado='pendiente').count(),
            'solicitudes_recepcionadas': SolicitudTesis.objects.filter(
                estado='recepcionado').count(),
            'solicitudes_aprobadas': SolicitudTesis.objects.filter(
                estado='aprobada').count(),
            'solicitudes_observadas': SolicitudTesis.objects.filter(
                estado='observada').count(),
            'autores_count': Autor.objects.count(),
        }

        # Tesis más recientes (solo 5)
        context['recent_tesis'] = Tesis.objects.all().order_by(
            '-fecha_creacion')[:5]

        # Solicitudes pendientes recientes (solo 5)
        context['recent_solicitudes'] = SolicitudTesis.objects.filter(
            estado='pendiente'
        ).order_by('-fecha_creacion')[:5]

        return context

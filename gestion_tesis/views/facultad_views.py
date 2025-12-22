"""
Vistas específicas para el rol de facultad
"""
from django.views.generic import TemplateView
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.urls import reverse_lazy

from gestion_tesis.mixins import BaseMixin
from gestion_tesis.models import SolicitudTesis
from gestion_tesis.utils.role_utils import is_facultad, get_user_facultad
from gestion_tesis.forms import UserProfileForm, CustomPasswordChangeForm


class FacultadRequiredMixin(LoginRequiredMixin):
    """
    Mixin que verifica que el usuario tenga el rol de facultad
    """

    def dispatch(self, request, *args, **kwargs):
        if not is_facultad(request.user):
            raise PermissionDenied(
                "No tienes permiso para acceder a esta sección.")
        return super().dispatch(request, *args, **kwargs)


class FacultadDashboardView(FacultadRequiredMixin, BaseMixin, TemplateView):
    """
    Dashboard principal para usuarios del rol de facultad
    """
    template_name = 'facultad/dashboard.html'

    breadcrumbs = [
        {'title': 'Dashboard', 'url': None, 'icon': 'fa-tachometer-alt'}
    ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Obtener todas las solicitudes de la facultad del usuario
        solicitudes_queryset = SolicitudTesis.objects.all()
        user_facultad = get_user_facultad(self.request.user)
        if user_facultad:
            solicitudes_queryset = solicitudes_queryset.filter(
                facultad=user_facultad)

        # Estadísticas por estado
        context['stats'] = {
            'total': solicitudes_queryset.count(),
            'pendientes': solicitudes_queryset.filter(estado='pendiente').count(),
            'recepcionadas': solicitudes_queryset.filter(estado='recepcionado').count(),
            'aprobadas': solicitudes_queryset.filter(estado='aprobada').count(),
            'observadas': solicitudes_queryset.filter(estado='observada').count(),
        }

        # Obtener el filtro de estado de la URL
        estado_filter = self.request.GET.get('estado', '')

        # Filtrar solicitudes según el estado seleccionado
        if estado_filter and estado_filter in [
                'pendiente', 'recepcionado', 'aprobada', 'observada']:
            solicitudes_filtradas = solicitudes_queryset.filter(
                estado=estado_filter)
            context['estado_actual'] = estado_filter
        else:
            solicitudes_filtradas = solicitudes_queryset
            context['estado_actual'] = 'todas'

        # Obtener las solicitudes más recientes (limitado a 10)
        context['solicitudes'] = solicitudes_filtradas.order_by(
            '-fecha_creacion')[:10]

        # Obtener las 5 solicitudes más recientes sin filtro para el widget
        context['recent_solicitudes'] = solicitudes_queryset.order_by(
            '-fecha_creacion')[:5]

        return context


class FacultadProfileView(FacultadRequiredMixin, BaseMixin, View):
    """
    Vista para mostrar y editar el perfil del usuario con rol de facultad.
    """
    template_name = 'facultad/profile.html'
    
    breadcrumbs = [
        {'title': 'Dashboard', 'url': reverse_lazy(
            'facultad:dashboard'), 'icon': 'fa-tachometer-alt'},
        {'title': 'Mi Perfil', 'url': None, 'icon': 'fa-user-circle'}
    ]
    
    def get_context_data(self, **kwargs):
        """Obtiene el contexto para la vista"""
        # View no tiene get_context_data, así que creamos el contexto manualmente
        context = {}
        # Obtener breadcrumbs del BreadcrumbMixin
        context['breadcrumbs'] = self.get_breadcrumbs()
        return context
    
    def get(self, request):
        profile_form = UserProfileForm(instance=request.user)
        password_form = CustomPasswordChangeForm(user=request.user)
        
        context = self.get_context_data()
        context.update({
            'active_tab': 'perfil',
            'profile_form': profile_form,
            'password_form': password_form,
        })
        
        return render(request, self.template_name, context)
    
    def post(self, request):
        active_tab = request.POST.get('active_tab', 'perfil')
        
        # Inicializar ambos formularios
        profile_form = UserProfileForm(instance=request.user)
        password_form = CustomPasswordChangeForm(user=request.user)
        
        if 'profile_submit' in request.POST:
            # Formulario de perfil enviado
            profile_form = UserProfileForm(request.POST, instance=request.user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(
                    request, 'Tu perfil ha sido actualizado con éxito.')
                return redirect('facultad:profile')
            else:
                active_tab = 'perfil'
                messages.error(
                    request, 'Por favor corrige los errores en el formulario.')
        
        elif 'password_submit' in request.POST:
            # Formulario de cambio de contraseña enviado
            password_form = CustomPasswordChangeForm(
                user=request.user, data=request.POST)
            if password_form.is_valid():
                user = password_form.save()
                # Mantener la sesión activa después del cambio de contraseña
                update_session_auth_hash(request, user)
                messages.success(
                    request, 'Tu contraseña ha sido actualizada con éxito.')
                return redirect('facultad:profile')
            else:
                active_tab = 'password'
                messages.error(
                    request, 'Por favor corrige los errores en el formulario.')
        
        context = self.get_context_data()
        context.update({
            'active_tab': active_tab,
            'profile_form': profile_form,
            'password_form': password_form,
        })
        
        return render(request, self.template_name, context)

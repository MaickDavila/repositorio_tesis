"""
Vistas específicas para el rol de facultad
"""
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied

from gestion_tesis.mixins import BaseMixin
from gestion_tesis.models import SolicitudTesis
from gestion_tesis.utils.role_utils import is_facultad, get_user_facultad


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
            'aprobadas': solicitudes_queryset.filter(estado='aprobada').count(),
            'observadas': solicitudes_queryset.filter(estado='observada').count(),
            'rechazadas': solicitudes_queryset.filter(estado='rechazada').count(),
        }

        # Obtener el filtro de estado de la URL
        estado_filter = self.request.GET.get('estado', '')

        # Filtrar solicitudes según el estado seleccionado
        if estado_filter and estado_filter in ['pendiente', 'aprobada', 'observada', 'rechazada']:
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

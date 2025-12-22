"""
Vistas específicas para el rol de recepción
"""
from django.views.generic import TemplateView
from django.db.models import Count, Q
from django.utils import timezone

from gestion_tesis.mixins import BaseMixin
from gestion_tesis.models import SolicitudTesis, Facultad
from gestion_tesis.mixins.permission_mixins import RecepcionRequiredMixin


class RecepcionDashboardView(RecepcionRequiredMixin, BaseMixin, TemplateView):
    """
    Dashboard principal para usuarios del rol de recepción
    Enfocado completamente en solicitudes
    """
    template_name = 'recepcion/dashboard.html'

    breadcrumbs = [
        {'title': 'Dashboard', 'url': None, 'icon': 'fa-tachometer-alt'}
    ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Obtener todas las solicitudes
        solicitudes_queryset = SolicitudTesis.objects.all()

        # Estadísticas generales
        context['stats'] = {
            'total': solicitudes_queryset.count(),
            'pendientes': solicitudes_queryset.filter(
                estado='pendiente').count(),
            'recepcionadas': solicitudes_queryset.filter(
                estado='recepcionado').count(),
            'aprobadas': solicitudes_queryset.filter(
                estado='aprobada').count(),
            'observadas': solicitudes_queryset.filter(
                estado='observada').count(),
        }

        # Estadísticas por facultad
        facultades_stats = Facultad.objects.annotate(
            total_solicitudes=Count('solicitudes_tesis'),
            pendientes=Count('solicitudes_tesis', filter=Q(
                solicitudes_tesis__estado='pendiente')),
            recepcionadas=Count('solicitudes_tesis', filter=Q(
                solicitudes_tesis__estado='recepcionado')),
            aprobadas=Count('solicitudes_tesis', filter=Q(
                solicitudes_tesis__estado='aprobada')),
            observadas=Count('solicitudes_tesis', filter=Q(
                solicitudes_tesis__estado='observada')),
        ).order_by('-total_solicitudes')[:10]

        context['facultades_stats'] = facultades_stats

        # Obtener el filtro de estado de la URL
        estado_filter = self.request.GET.get('estado', '')
        facultad_filter = self.request.GET.get('facultad', '')

        # Filtrar solicitudes según el estado seleccionado
        solicitudes_filtradas = solicitudes_queryset
        if estado_filter and estado_filter in [
                'pendiente', 'recepcionado', 'aprobada', 'observada']:
            solicitudes_filtradas = solicitudes_filtradas.filter(
                estado=estado_filter)
            context['estado_actual'] = estado_filter
        else:
            context['estado_actual'] = 'todas'

        # Filtrar por facultad si se proporciona
        if facultad_filter:
            solicitudes_filtradas = solicitudes_filtradas.filter(
                facultad_id=facultad_filter)
            context['facultad_actual'] = int(facultad_filter)
        else:
            context['facultad_actual'] = None

        # Obtener las solicitudes más recientes (limitado a 15)
        context['solicitudes'] = solicitudes_filtradas.order_by(
            '-fecha_creacion')[:15]

        # Obtener las 10 solicitudes más recientes sin filtro para el widget
        context['recent_solicitudes'] = solicitudes_queryset.order_by(
            '-fecha_creacion')[:10]

        # Solicitudes pendientes urgentes (más de 7 días)
        fecha_limite = timezone.now() - timezone.timedelta(days=7)
        context['solicitudes_urgentes'] = solicitudes_queryset.filter(
            estado='pendiente',
            fecha_creacion__lte=fecha_limite
        ).order_by('fecha_creacion')[:10]

        # Solicitudes del día
        hoy = timezone.now().date()
        context['solicitudes_hoy'] = solicitudes_queryset.filter(
            fecha_creacion__date=hoy).count()

        # Solicitudes de esta semana
        inicio_semana = hoy - timezone.timedelta(days=hoy.weekday())
        context['solicitudes_semana'] = solicitudes_queryset.filter(
            fecha_creacion__date__gte=inicio_semana).count()

        # Solicitudes del mes
        inicio_mes = hoy.replace(day=1)
        context['solicitudes_mes'] = solicitudes_queryset.filter(
            fecha_creacion__date__gte=inicio_mes).count()

        # Lista de facultades para el filtro
        context['facultades'] = Facultad.objects.all().order_by('nombre')

        return context

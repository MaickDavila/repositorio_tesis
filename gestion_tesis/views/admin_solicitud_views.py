"""
Vistas para que los administradores gestionen solicitudes de tesis
"""
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView
from django.views import View
from django.urls import reverse_lazy
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse

from gestion_tesis.models import SolicitudTesis
from gestion_tesis.forms.solicitud_estado_form import (
    CambiarEstadoSolicitudForm, SolicitudObservacionForm
)
from gestion_tesis.forms.recepcion_form import RecepcionCambiarEstadoForm
from gestion_tesis.mixins import BaseMixin
from gestion_tesis.utils.role_utils import is_admin, is_recepcion


class AdminRequiredMixin(LoginRequiredMixin):
    """
    Mixin que verifica que el usuario tenga el rol de admin o recepción
    """

    def dispatch(self, request, *args, **kwargs):
        if not (is_admin(request.user) or is_recepcion(request.user)):
            raise PermissionDenied(
                "Solo los administradores y recepción pueden acceder a esta sección.")
        return super().dispatch(request, *args, **kwargs)


class AdminSolicitudListView(AdminRequiredMixin, BaseMixin, ListView):
    """
    Vista para listar todas las solicitudes de tesis (para admin)
    """
    model = SolicitudTesis
    template_name = 'admin/solicitudes/solicitud_list.html'
    context_object_name = 'solicitudes'
    paginate_by = 15

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy(
            'home'), 'icon': 'fas fa-home'},
        {'title': 'Solicitudes', 'url': None, 'icon': 'fas fa-file-alt'}
    ]

    def get_queryset(self):
        queryset = super().get_queryset()

        # Filtrar por estado si se proporciona
        estado = self.request.GET.get('estado', '')
        if estado and estado in [
                'pendiente', 'recepcionado', 'aprobada', 'observada']:
            queryset = queryset.filter(estado=estado)

        # Filtrar por facultad si se proporciona
        facultad_id = self.request.GET.get('facultad', '')
        if facultad_id:
            queryset = queryset.filter(facultad_id=facultad_id)

        # Filtrar por búsqueda si se proporciona
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.filter(titulo__icontains=search)

        return queryset.order_by('-fecha_creacion')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from gestion_tesis.models import Facultad

        context['estado_filter'] = self.request.GET.get('estado', '')
        context['facultad_filter'] = self.request.GET.get('facultad', '')
        context['search_query'] = self.request.GET.get('search', '')
        context['facultades'] = Facultad.objects.all().order_by('nombre')
        return context


class AdminSolicitudDetailView(AdminRequiredMixin, BaseMixin, DetailView):
    """
    Vista para ver el detalle de una solicitud (para admin)
    """
    model = SolicitudTesis
    template_name = 'admin/solicitudes/solicitud_detail.html'
    context_object_name = 'solicitud'

    def get_breadcrumbs(self):
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'home'), 'icon': 'fas fa-home'},
            {'title': 'Solicitudes', 'url': reverse_lazy(
                'admin_solicitudes:lista'), 'icon': 'fas fa-file-alt'},
            {'title': self.object.titulo, 'url': None, 'icon': 'fas fa-eye'}
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Obtener historial de estados
        context['historial'] = self.object.historial_estados.all()[:10]
        # Obtener observaciones
        context['observaciones'] = self.object.observaciones.all()
        context['observaciones_pendientes'] = (
            self.object.obtener_observaciones_pendientes()
        )

        # Formularios según el rol
        if is_recepcion(self.request.user):
            # Formulario específico para recepción
            context['recepcion_form'] = RecepcionCambiarEstadoForm(
                estado_actual=self.object.estado
            )
        else:
            # Formulario completo para admin
            context['cambiar_estado_form'] = CambiarEstadoSolicitudForm(
                estado_actual=self.object.estado
            )

        context['observacion_form'] = SolicitudObservacionForm()
        context['breadcrumbs'] = self.get_breadcrumbs()
        return context


class CambiarEstadoSolicitudView(AdminRequiredMixin, View):
    """
    Vista para cambiar el estado de una solicitud
    """

    def post(self, request, pk):
        solicitud = get_object_or_404(SolicitudTesis, pk=pk)
        form = CambiarEstadoSolicitudForm(
            request.POST, estado_actual=solicitud.estado)

        if form.is_valid():
            nuevo_estado = form.cleaned_data['nuevo_estado']
            observacion = form.cleaned_data.get('observacion', '')

            # Cambiar el estado
            solicitud.cambiar_estado(
                nuevo_estado=nuevo_estado,
                usuario=request.user,
                observacion=observacion
            )

            messages.success(
                request, f'Solicitud {solicitud.get_estado_display().lower()} exitosamente.')
        else:
            messages.error(
                request, 'Error al cambiar el estado de la solicitud.')

        return redirect('admin_solicitudes:detalle', pk=solicitud.pk)


class CrearObservacionSolicitudView(AdminRequiredMixin, View):
    """
    Vista para crear una observación sobre una solicitud
    """

    def post(self, request, pk):
        solicitud = get_object_or_404(SolicitudTesis, pk=pk)
        form = SolicitudObservacionForm(request.POST, request.FILES)

        if form.is_valid():
            observacion = form.save(commit=False)
            observacion.solicitud = solicitud
            observacion.usuario = request.user
            observacion.save()

            # Guardar las capturas de pantalla si se proporcionaron
            from gestion_tesis.models import SolicitudObservacionCaptura

            capturas = []
            for i in range(1, 4):
                captura_field = form.cleaned_data.get(f'captura_{i}')
                if captura_field:
                    capturas.append(captura_field)

            # Guardar las capturas con orden
            for orden, captura_file in enumerate(capturas):
                SolicitudObservacionCaptura.objects.create(
                    observacion=observacion,
                    imagen=captura_file,
                    orden=orden
                )

            messages.success(request, 'Observación creada exitosamente.')
        else:
            messages.error(request, 'Error al crear la observación.')

        return redirect('admin_solicitudes:detalle', pk=solicitud.pk)


class ResolverObservacionSolicitudView(AdminRequiredMixin, View):
    """
    Vista para marcar una observación como resuelta
    """

    def post(self, request, pk, observacion_id):
        solicitud = get_object_or_404(SolicitudTesis, pk=pk)
        observacion = get_object_or_404(
            solicitud.observaciones, pk=observacion_id)

        observacion.marcar_como_resuelta(usuario_resolucion=request.user)
        messages.success(request, 'Observación marcada como resuelta.')

        return redirect('admin_solicitudes:detalle', pk=solicitud.pk)


class CambiarEstadoSolicitudAjaxView(AdminRequiredMixin, View):
    """
    Vista AJAX para cambiar el estado de una solicitud
    """

    def post(self, request, pk):
        solicitud = get_object_or_404(SolicitudTesis, pk=pk)
        form = CambiarEstadoSolicitudForm(
            request.POST, estado_actual=solicitud.estado)

        if form.is_valid():
            nuevo_estado = form.cleaned_data['nuevo_estado']
            observacion = form.cleaned_data.get('observacion', '')

            # Cambiar el estado
            solicitud.cambiar_estado(
                nuevo_estado=nuevo_estado,
                usuario=request.user,
                observacion=observacion
            )

            return JsonResponse({
                'success': True,
                'message': f'Solicitud {solicitud.get_estado_display().lower()} exitosamente.',
                'estado': solicitud.estado,
                'estado_display': solicitud.get_estado_display()
            })
        else:
            return JsonResponse({
                'success': False,
                'message': 'Error al cambiar el estado de la solicitud.',
                'errors': form.errors
            }, status=400)

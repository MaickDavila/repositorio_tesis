"""
Vistas para gestionar solicitudes de tesis
"""
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.core.exceptions import PermissionDenied

from gestion_tesis.models import SolicitudTesis
from gestion_tesis.forms.solicitud_form import SolicitudTesisForm
from gestion_tesis.mixins import BaseMixin
from gestion_tesis.utils.role_utils import is_facultad, get_user_facultad


class SolicitudRequiredMixin(LoginRequiredMixin):
    """
    Mixin que verifica que el usuario tenga el rol de facultad
    """

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('auth:login')

        if not is_facultad(request.user):
            messages.error(
                request, 'Solo los usuarios con rol de facultad pueden acceder a esta sección.')
            # Redirigir según el rol del usuario
            from gestion_tesis.utils.role_utils import is_admin
            if is_admin(request.user):
                return redirect('home')
            return redirect('auth:login')

        return super().dispatch(request, *args, **kwargs)


class SolicitudListView(SolicitudRequiredMixin, BaseMixin, ListView):
    """
    Vista para listar solicitudes de tesis
    """
    model = SolicitudTesis
    template_name = 'solicitudes/solicitud_list.html'
    context_object_name = 'solicitudes'
    paginate_by = 10

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy(
            'facultad:dashboard'), 'icon': 'fa-home'},
        {'title': 'Solicitudes', 'url': None, 'icon': 'fa-file-alt'}
    ]

    def get_queryset(self):
        queryset = super().get_queryset()

        # Filtrar por facultad del usuario si tiene una asignada
        user_facultad = get_user_facultad(self.request.user)
        if user_facultad:
            queryset = queryset.filter(facultad=user_facultad)

        # Filtrar por estado si se proporciona
        estado = self.request.GET.get('estado', '')
        if estado and estado in ['pendiente', 'aprobada', 'observada', 'rechazada']:
            queryset = queryset.filter(estado=estado)

        # Filtrar por búsqueda si se proporciona
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.filter(titulo__icontains=search)

        return queryset.order_by('-fecha_creacion')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['estado_filter'] = self.request.GET.get('estado', '')
        context['search_query'] = self.request.GET.get('search', '')
        return context


class SolicitudDetailView(SolicitudRequiredMixin, BaseMixin, DetailView):
    """
    Vista para ver el detalle de una solicitud
    """
    model = SolicitudTesis
    template_name = 'solicitudes/solicitud_detail.html'
    context_object_name = 'solicitud'

    def dispatch(self, request, *args, **kwargs):
        # Verificar que la solicitud pertenezca a la facultad del usuario
        solicitud = get_object_or_404(SolicitudTesis, pk=kwargs.get('pk'))
        user_facultad = get_user_facultad(request.user)

        if not user_facultad:
            messages.error(
                request, 'No tienes una facultad asignada. Contacta al administrador para que te asigne una facultad.')
            return redirect('solicitudes:lista')

        if solicitud.facultad != user_facultad:
            messages.error(
                request, 'No tienes permiso para ver esta solicitud. Solo puedes ver solicitudes de tu facultad.')
            return redirect('solicitudes:lista')

        return super().dispatch(request, *args, **kwargs)

    def get_breadcrumbs(self):
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'facultad:dashboard'), 'icon': 'fa-home'},
            {'title': 'Solicitudes', 'url': reverse_lazy(
                'solicitudes:lista'), 'icon': 'fa-file-alt'},
            {'title': self.object.titulo, 'url': None, 'icon': 'fa-eye'}
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Obtener historial de estados
        context['historial'] = self.object.historial_estados.all()[:10]
        # Obtener observaciones
        context['observaciones'] = self.object.observaciones.all()
        context['observaciones_pendientes'] = self.object.obtener_observaciones_pendientes()
        return context


class SolicitudCreateView(SolicitudRequiredMixin, BaseMixin, CreateView):
    """
    Vista para crear una nueva solicitud de tesis
    """
    model = SolicitudTesis
    form_class = SolicitudTesisForm
    template_name = 'solicitudes/solicitud_form.html'
    success_url = reverse_lazy('solicitudes:lista')

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy(
            'facultad:dashboard'), 'icon': 'fa-home'},
        {'title': 'Solicitudes', 'url': reverse_lazy(
            'solicitudes:lista'), 'icon': 'fa-file-alt'},
        {'title': 'Nueva Solicitud', 'url': None, 'icon': 'fa-plus'}
    ]

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        # Asignar el usuario creador
        form.instance.usuario_creador = self.request.user
        # Asignar la facultad del usuario (siempre, para asegurar que esté correcta)
        user_facultad = get_user_facultad(self.request.user)
        if user_facultad:
            form.instance.facultad = user_facultad
        messages.success(
            self.request, 'Solicitud creada exitosamente. Está pendiente de revisión.')
        return super().form_valid(form)


class SolicitudUpdateView(SolicitudRequiredMixin, BaseMixin, UpdateView):
    """
    Vista para editar una solicitud de tesis
    """
    model = SolicitudTesis
    form_class = SolicitudTesisForm
    template_name = 'solicitudes/solicitud_form.html'
    success_url = reverse_lazy('solicitudes:lista')

    def get_breadcrumbs(self):
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'facultad:dashboard'), 'icon': 'fa-home'},
            {'title': 'Solicitudes', 'url': reverse_lazy(
                'solicitudes:lista'), 'icon': 'fa-file-alt'},
            {'title': f'Editar: {self.object.titulo}',
                'url': None, 'icon': 'fa-edit'}
        ]

    def dispatch(self, request, *args, **kwargs):
        solicitud = get_object_or_404(SolicitudTesis, pk=kwargs.get('pk'))
        user_facultad = get_user_facultad(request.user)

        if not user_facultad:
            messages.error(
                request, 'No tienes una facultad asignada. Contacta al administrador para que te asigne una facultad.')
            return redirect('solicitudes:lista')

        # Verificar que la solicitud pertenezca a la facultad del usuario
        if solicitud.facultad != user_facultad:
            messages.error(
                request, 'No tienes permiso para editar esta solicitud. Solo puedes editar solicitudes de tu facultad.')
            return redirect('solicitudes:lista')

        if not solicitud.puede_editarse():
            messages.error(
                request, 'Esta solicitud no puede ser editada en su estado actual.')
            return redirect('solicitudes:detalle', pk=solicitud.pk)
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        # Si la solicitud estaba observada, al editarla debe volver a pendiente
        if self.object.estado == 'observada':
            from gestion_tesis.models.solicitud_historial import SolicitudHistorialEstado
            estado_anterior = self.object.estado
            # Cambiamos el estado en el objeto de la instancia del formulario
            # para que se guarde una sola vez con el form.save()
            form.instance.estado = 'pendiente'

            # Registramos en el historial manualmente para evitar el double save de cambiar_estado()
            detalle = self.request.POST.get(
                'correccion_detalle', 'Solicitud corregida por la facultad')

            SolicitudHistorialEstado.objects.create(
                solicitud=form.instance,
                estado_anterior=estado_anterior,
                estado_nuevo='pendiente',
                usuario=self.request.user,
                observacion=detalle
            )
            # Marcamos que es una corrección para el signal
            form.instance._is_correction = True

            messages.success(
                self.request,
                'Solicitud actualizada y enviada nuevamente para revisión.'
            )
        else:
            messages.success(
                self.request, 'Solicitud actualizada exitosamente.')

        return super().form_valid(form)


class SolicitudDeleteView(SolicitudRequiredMixin, BaseMixin, DeleteView):
    """
    Vista para eliminar una solicitud de tesis
    """
    model = SolicitudTesis
    template_name = 'solicitudes/solicitud_confirm_delete.html'
    success_url = reverse_lazy('solicitudes:lista')

    def get_breadcrumbs(self):
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'facultad:dashboard'), 'icon': 'fa-home'},
            {'title': 'Solicitudes', 'url': reverse_lazy(
                'solicitudes:lista'), 'icon': 'fa-file-alt'},
            {'title': 'Eliminar Solicitud', 'url': None, 'icon': 'fa-trash'}
        ]

    def dispatch(self, request, *args, **kwargs):
        solicitud = get_object_or_404(SolicitudTesis, pk=kwargs.get('pk'))
        user_facultad = get_user_facultad(request.user)

        if not user_facultad:
            messages.error(
                request, 'No tienes una facultad asignada. Contacta al administrador para que te asigne una facultad.')
            return redirect('solicitudes:lista')

        # Verificar que la solicitud pertenezca a la facultad del usuario
        if solicitud.facultad != user_facultad:
            messages.error(
                request, 'No tienes permiso para eliminar esta solicitud. Solo puedes eliminar solicitudes de tu facultad.')
            return redirect('solicitudes:lista')

        if not solicitud.puede_editarse():
            messages.error(
                request, 'Esta solicitud no puede ser eliminada en su estado actual.')
            return redirect('solicitudes:detalle', pk=solicitud.pk)
        return super().dispatch(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Solicitud eliminada exitosamente.')
        return super().delete(request, *args, **kwargs)

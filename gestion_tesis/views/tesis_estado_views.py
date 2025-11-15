"""
Vistas para gestionar el estado de las tesis
"""
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import View
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse

from gestion_tesis.models import Tesis, TesisObservacion
from gestion_tesis.forms.tesis_estado_form import CambiarEstadoTesisForm, TesisObservacionForm
from gestion_tesis.utils.role_utils import is_admin
from gestion_tesis.mixins import BaseMixin


class CambiarEstadoTesisView(LoginRequiredMixin, View):
    """
    Vista para cambiar el estado de una tesis (solo admins)
    """
    def dispatch(self, request, *args, **kwargs):
        if not is_admin(request.user):
            raise PermissionDenied("Solo los administradores pueden cambiar el estado de las tesis.")
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, pk):
        tesis = get_object_or_404(Tesis, pk=pk)
        form = CambiarEstadoTesisForm(request.POST, estado_actual=tesis.estado)

        if form.is_valid():
            nuevo_estado = form.cleaned_data['nuevo_estado']
            observacion = form.cleaned_data.get('observacion', '')

            # Usar el método del modelo para cambiar el estado
            if tesis.cambiar_estado(nuevo_estado, usuario=request.user, observacion=observacion):
                estado_display = dict(Tesis.ESTADO_CHOICES)[nuevo_estado]
                messages.success(
                    request,
                    f'El estado de la tesis ha sido cambiado a "{estado_display}" exitosamente.'
                )
            else:
                messages.error(request, 'Error al cambiar el estado de la tesis.')

        else:
            messages.error(request, 'Por favor, corrija los errores en el formulario.')

        return redirect('tesis:detalle', pk=tesis.pk)


class CrearObservacionTesisView(LoginRequiredMixin, View):
    """
    Vista para crear una observación sobre una tesis
    """
    def dispatch(self, request, *args, **kwargs):
        if not is_admin(request.user):
            raise PermissionDenied("Solo los administradores pueden crear observaciones.")
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, pk):
        tesis = get_object_or_404(Tesis, pk=pk)
        form = TesisObservacionForm(request.POST)

        if form.is_valid():
            observacion = form.save(commit=False)
            observacion.tesis = tesis
            observacion.usuario = request.user
            observacion.save()

            messages.success(request, 'Observación creada exitosamente.')
        else:
            messages.error(request, 'Por favor, corrija los errores en el formulario.')

        return redirect('tesis:detalle', pk=tesis.pk)


class ResolverObservacionView(LoginRequiredMixin, View):
    """
    Vista para marcar una observación como resuelta
    """
    def post(self, request, observacion_id):
        observacion = get_object_or_404(TesisObservacion, pk=observacion_id)
        
        # Solo el usuario que creó la observación o un admin puede resolverla
        if observacion.usuario != request.user and not is_admin(request.user):
            raise PermissionDenied("No tienes permiso para resolver esta observación.")

        observacion.marcar_como_resuelta(usuario_resolucion=request.user)
        messages.success(request, 'Observación marcada como resuelta.')

        return redirect('tesis:detalle', pk=observacion.tesis.pk)


class CambiarEstadoTesisAjaxView(LoginRequiredMixin, View):
    """
    Vista AJAX para cambiar el estado de una tesis
    """
    def dispatch(self, request, *args, **kwargs):
        if not is_admin(request.user):
            return JsonResponse({'success': False, 'error': 'No tienes permiso para realizar esta acción.'}, status=403)
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, pk):
        tesis = get_object_or_404(Tesis, pk=pk)
        nuevo_estado = request.POST.get('nuevo_estado')
        observacion = request.POST.get('observacion', '')

        if nuevo_estado not in dict(Tesis.ESTADO_CHOICES).keys():
            return JsonResponse({
                'success': False,
                'error': 'Estado inválido.'
            }, status=400)

        if tesis.cambiar_estado(nuevo_estado, usuario=request.user, observacion=observacion):
            return JsonResponse({
                'success': True,
                'message': f'Estado cambiado a "{dict(Tesis.ESTADO_CHOICES)[nuevo_estado]}" exitosamente.',
                'nuevo_estado': nuevo_estado,
                'nuevo_estado_display': dict(Tesis.ESTADO_CHOICES)[nuevo_estado]
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Error al cambiar el estado.'
            }, status=400)


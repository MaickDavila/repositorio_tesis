"""
Mixins para control de acceso basado en roles
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages

from gestion_tesis.utils.role_utils import (
    is_admin, is_recepcion, is_digitador, is_facultad,
    has_permission
)


class AdminRequiredMixin(LoginRequiredMixin):
    """
    Mixin que verifica que el usuario tenga el rol de administrador
    """
    login_url = '/auth/login/'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(self.login_url)

        if not is_admin(request.user):
            messages.error(
                request,
                'No tienes permiso para acceder a esta sección. '
                'Se requiere rol de administrador.'
            )
            return redirect('home')

        return super().dispatch(request, *args, **kwargs)


class RecepcionRequiredMixin(LoginRequiredMixin):
    """
    Mixin que verifica que el usuario tenga el rol de recepción o administrador
    """
    login_url = '/auth/login/'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(self.login_url)

        if not (is_admin(request.user) or is_recepcion(request.user)):
            messages.error(
                request,
                'No tienes permiso para acceder a esta sección. '
                'Se requiere rol de recepción o administrador.'
            )
            return redirect('home')

        return super().dispatch(request, *args, **kwargs)


class DigitadorRequiredMixin(LoginRequiredMixin):
    """
    Mixin que verifica que el usuario tenga el rol de digitador, recepción o administrador
    """
    login_url = '/auth/login/'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(self.login_url)

        roles_allowed = (
            is_admin(request.user) or
            is_recepcion(request.user) or
            is_digitador(request.user)
        )
        if not roles_allowed:
            messages.error(
                request,
                'No tienes permiso para acceder a esta sección. '
                'Se requiere rol de digitador, recepción o administrador.'
            )
            return redirect('home')

        return super().dispatch(request, *args, **kwargs)


class FacultadRequiredMixin(LoginRequiredMixin):
    """
    Mixin que verifica que el usuario tenga el rol de facultad
    """
    login_url = '/auth/login/'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(self.login_url)

        if not is_facultad(request.user):
            messages.error(
                request,
                'No tienes permiso para acceder a esta sección. '
                'Se requiere rol de facultad.'
            )
            # Redirigir según el rol del usuario
            if is_admin(request.user):
                return redirect('home')
            return redirect(self.login_url)

        return super().dispatch(request, *args, **kwargs)


class PermissionRequiredMixin(LoginRequiredMixin):
    """
    Mixin genérico que verifica permisos específicos
    """
    login_url = '/auth/login/'
    required_permission = None

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(self.login_url)

        if self.required_permission:
            if not has_permission(request.user, self.required_permission):
                messages.error(
                    request,
                    f'No tienes permiso para realizar esta acción. '
                    f'Se requiere el permiso: {self.required_permission}'
                )
                return redirect('home')

        return super().dispatch(request, *args, **kwargs)

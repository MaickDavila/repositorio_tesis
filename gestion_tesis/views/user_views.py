from django.contrib import messages
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import ListView, CreateView, UpdateView, View
from django.views.generic.detail import BaseDetailView
from django.shortcuts import redirect

from ..mixins.base_mixin import BaseMixin
from ..forms.user_form import UserForm, UserCreateForm
from ..utils.role_utils import is_admin


class UserListView(BaseMixin, ListView):
    """Vista para listar usuarios"""
    model = User
    template_name = 'usuarios/user_list.html'
    context_object_name = 'usuarios'
    paginate_by = 10

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Usuarios', 'url': None, 'icon': 'fa-users'}
    ]

    def dispatch(self, request, *args, **kwargs):
        if not is_admin(request.user):
            messages.error(
                request, 'No tienes permisos para acceder a esta sección.')
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        queryset = User.objects.all().select_related(
            'perfil', 'perfil__facultad').prefetch_related('groups').order_by('username')

        search_query = self.request.GET.get('search', '')
        rol = self.request.GET.get('rol', '')

        if search_query:
            queryset = queryset.filter(
                username__icontains=search_query
            ) | queryset.filter(
                first_name__icontains=search_query
            ) | queryset.filter(
                last_name__icontains=search_query
            ) | queryset.filter(
                email__icontains=search_query
            )

        if rol:
            queryset = queryset.filter(groups__name=rol)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['rol_filter'] = self.request.GET.get('rol', '')
        return context


class UserCreateView(BaseMixin, CreateView):
    """Vista para crear un nuevo usuario"""
    model = User
    form_class = UserCreateForm
    template_name = 'usuarios/user_form.html'
    success_url = reverse_lazy('usuarios:lista')

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Usuarios', 'url': reverse_lazy(
            'usuarios:lista'), 'icon': 'fa-users'},
        {'title': 'Nuevo Usuario', 'url': None, 'icon': 'fa-user-plus'}
    ]

    def dispatch(self, request, *args, **kwargs):
        if not is_admin(request.user):
            messages.error(
                request, 'No tienes permisos para realizar esta acción.')
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Nuevo Usuario'
        context['button_text'] = 'Crear Usuario'
        context['is_create'] = True
        return context

    def form_valid(self, form):
        messages.success(
            self.request, f'Usuario {form.cleaned_data["username"]} creado correctamente.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request, 'Error al crear el usuario. Por favor, revise los datos.')
        return super().form_invalid(form)


class UserUpdateView(BaseMixin, UpdateView):
    """Vista para actualizar un usuario"""
    model = User
    form_class = UserForm
    template_name = 'usuarios/user_form.html'
    success_url = reverse_lazy('usuarios:lista')

    def dispatch(self, request, *args, **kwargs):
        if not is_admin(request.user):
            messages.error(
                request, 'No tienes permisos para realizar esta acción.')
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)

    def get_breadcrumbs(self):
        user = self.get_object()
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'home'), 'icon': 'fa-home'},
            {'title': 'Usuarios', 'url': reverse_lazy(
                'usuarios:lista'), 'icon': 'fa-users'},
            {'title': f'Editar: {user.username}',
                'url': None, 'icon': 'fa-user-edit'}
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Usuario'
        context['button_text'] = 'Actualizar Usuario'
        context['is_create'] = False
        return context

    def form_valid(self, form):
        messages.success(
            self.request, f'Usuario {self.object.username} actualizado correctamente.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request, 'Error al actualizar el usuario. Por favor, revise los datos.')
        return super().form_invalid(form)


@method_decorator(csrf_exempt, name='dispatch')
class UserDeleteView(BaseMixin, BaseDetailView):
    """Vista para eliminar un usuario vía AJAX"""
    model = User

    def post(self, request, *args, **kwargs):
        if not is_admin(request.user):
            return JsonResponse({'success': False, 'message': 'No tienes permisos para esta acción.'}, status=403)

        user = self.get_object()
        if user == request.user:
            return JsonResponse({'success': False, 'message': 'No puedes eliminarte a ti mismo.'}, status=400)

        try:
            username = user.username
            user.delete()
            return JsonResponse({'success': True, 'message': f'Usuario {username} eliminado correctamente.'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'Error al eliminar: {str(e)}'}, status=500)

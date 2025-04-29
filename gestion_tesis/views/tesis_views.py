from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from django.views.generic.detail import BaseDetailView

from ..mixins.base_mixin import BaseMixin
from ..models.tesis import Tesis
from gestion_tesis.forms.tesis_form import TesisForm


class TesisListView(BaseMixin, ListView):
    """Vista para listar tesis"""
    model = Tesis
    template_name = 'tesis/tesis_list.html'
    context_object_name = 'tesis_list'
    paginate_by = 10
    
    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Tesis', 'url': None, 'icon': 'fa-book'}
    ]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        # Filtrar por búsqueda si existe
        search_query = self.request.GET.get('search', '')
        estado = self.request.GET.get('estado', '')
        
        if search_query:
            queryset = queryset.filter(titulo__icontains=search_query)
        
        if estado:
            queryset = queryset.filter(estado=estado)
            
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['estado_filter'] = self.request.GET.get('estado', '')
        return context


class TesisCreateView(BaseMixin, CreateView):
    """Vista para crear una nueva tesis"""
    model = Tesis
    form_class = TesisForm
    template_name = 'tesis/tesis_form.html'
    success_url = reverse_lazy('tesis:lista')
    
    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Tesis', 'url': reverse_lazy('tesis:lista'), 'icon': 'fa-book'},
        {'title': 'Nueva Tesis', 'url': None, 'icon': 'fa-plus'}
    ]
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Nueva Tesis'
        context['button_text'] = 'Guardar Tesis'
        context['is_create'] = True
        return context
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Tesis registrada correctamente.')
        return response
        
    def form_invalid(self, form):
        messages.error(self.request, 'Error al registrar la tesis. Por favor, revise los datos ingresados.')
        return super().form_invalid(form)


class TesisUpdateView(BaseMixin, UpdateView):
    """Vista para actualizar una tesis existente"""
    model = Tesis
    form_class = TesisForm
    template_name = 'tesis/tesis_form.html'
    success_url = reverse_lazy('tesis:lista')
    
    def get_breadcrumbs(self):
        tesis = self.get_object()
        return [
            {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
            {'title': 'Tesis', 'url': reverse_lazy('tesis:lista'), 'icon': 'fa-book'},
            {'title': f'Editar: {tesis.titulo}', 'url': None, 'icon': 'fa-edit'}
        ]
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Tesis'
        context['button_text'] = 'Actualizar Tesis'
        context['is_create'] = False
        return context
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Tesis actualizada correctamente.')
        return response
        
    def form_invalid(self, form):
        messages.error(self.request, 'Error al actualizar la tesis. Por favor, revise los datos ingresados.')
        return super().form_invalid(form)


class TesisDetailView(BaseMixin, DetailView):
    """Vista para ver detalles de una tesis"""
    model = Tesis
    template_name = 'tesis/tesis_detail.html'
    context_object_name = 'tesis'
    
    def get_breadcrumbs(self):
        tesis = self.get_object()
        return [
            {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
            {'title': 'Tesis', 'url': reverse_lazy('tesis:lista'), 'icon': 'fa-book'},
            {'title': tesis.titulo, 'url': None, 'icon': 'fa-eye'}
        ]


@method_decorator(csrf_exempt, name='dispatch')
class TesisDeleteView(BaseMixin, BaseDetailView):
    """Vista API para eliminar una tesis mediante AJAX y SweetAlert2"""
    model = Tesis
    
    def post(self, request, *args, **kwargs):
        tesis = self.get_object()
        try:
            titulo_tesis = tesis.titulo
            tesis.delete()
            return JsonResponse({
                'success': True,
                'message': f'La tesis "{titulo_tesis}" ha sido eliminada correctamente.'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Error al eliminar la tesis: {str(e)}'
            }, status=500)
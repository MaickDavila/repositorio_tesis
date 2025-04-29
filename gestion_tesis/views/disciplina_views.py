from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.views.generic.detail import BaseDetailView
from django.http import JsonResponse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from gestion_tesis.models.disciplina import Disciplina
from gestion_tesis.forms.disciplina_form import DisciplinaForm
from gestion_tesis.mixins.breadcrumb_mixin import BreadcrumbMixin


class DisciplinaListView(LoginRequiredMixin, BreadcrumbMixin, ListView):
    model = Disciplina
    template_name = 'disciplinas/disciplina_list.html'
    context_object_name = 'disciplinas'
    paginate_by = 10
    
    breadcrumbs = [
        {'title': 'Inicio', 'url': '/'},
        {'title': 'Disciplinas', 'active': True}
    ]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(nombre__icontains=search_query) | queryset.filter(codigo__icontains=search_query)
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        return context


class DisciplinaDetailView(LoginRequiredMixin, BreadcrumbMixin, DetailView):
    model = Disciplina
    template_name = 'disciplinas/disciplina_detail.html'
    context_object_name = 'disciplina'
    
    def get_breadcrumbs(self):
        return [
            {'title': 'Inicio', 'url': '/'},
            {'title': 'Disciplinas', 'url': reverse_lazy('disciplinas:lista')},
            {'title': self.object.nombre, 'active': True}
        ]


class DisciplinaCreateView(LoginRequiredMixin, BreadcrumbMixin, CreateView):
    model = Disciplina
    form_class = DisciplinaForm
    template_name = 'disciplinas/disciplina_form.html'
    success_url = reverse_lazy('disciplinas:lista')
    
    breadcrumbs = [
        {'title': 'Inicio', 'url': '/'},
        {'title': 'Disciplinas', 'url': reverse_lazy('disciplinas:lista')},
        {'title': 'Nueva Disciplina', 'active': True}
    ]
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Nueva Disciplina'
        context['button_text'] = 'Guardar'
        return context


class DisciplinaUpdateView(LoginRequiredMixin, BreadcrumbMixin, UpdateView):
    model = Disciplina
    form_class = DisciplinaForm
    template_name = 'disciplinas/disciplina_form.html'
    success_url = reverse_lazy('disciplinas:lista')
    
    def get_breadcrumbs(self):
        return [
            {'title': 'Inicio', 'url': '/'},
            {'title': 'Disciplinas', 'url': reverse_lazy('disciplinas:lista')},
            {'title': f'Editar {self.object.nombre}', 'active': True}
        ]
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Disciplina'
        context['button_text'] = 'Actualizar'
        return context


@method_decorator(csrf_exempt, name='dispatch')
class DisciplinaDeleteView(LoginRequiredMixin, BreadcrumbMixin, BaseDetailView):
    """Vista API para eliminar una disciplina mediante AJAX y SweetAlert2"""
    model = Disciplina
    
    def post(self, request, *args, **kwargs):
        disciplina = self.get_object()
        try:
            nombre = disciplina.nombre
            disciplina.delete()
            return JsonResponse({
                'success': True,
                'message': f'La disciplina "{nombre}" ha sido eliminada correctamente.'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Error al eliminar la disciplina: {str(e)}'
            }, status=500)
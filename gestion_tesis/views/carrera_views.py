from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.views.generic.detail import BaseDetailView
from django.http import JsonResponse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from gestion_tesis.models.carrera import Carrera
from gestion_tesis.forms.carrera_form import CarreraForm
from gestion_tesis.mixins.breadcrumb_mixin import BreadcrumbMixin


class CarreraListView(LoginRequiredMixin, BreadcrumbMixin, ListView):
    model = Carrera
    template_name = 'carreras/carrera_list.html'
    context_object_name = 'carreras'
    paginate_by = 10
    
    breadcrumbs = [
        {'title': 'Inicio', 'url': '/'},
        {'title': 'Carreras', 'active': True}
    ]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(nombre__icontains=search_query)
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        return context


class CarreraDetailView(LoginRequiredMixin, BreadcrumbMixin, DetailView):
    model = Carrera
    template_name = 'carreras/carrera_detail.html'
    context_object_name = 'carrera'
    
    def get_breadcrumbs(self):
        return [
            {'title': 'Inicio', 'url': '/'},
            {'title': 'Carreras', 'url': reverse_lazy('carreras:lista')},
            {'title': self.object.nombre, 'active': True}
        ]


class CarreraCreateView(LoginRequiredMixin, BreadcrumbMixin, CreateView):
    model = Carrera
    form_class = CarreraForm
    template_name = 'carreras/carrera_form.html'
    success_url = reverse_lazy('carreras:lista')
    
    breadcrumbs = [
        {'title': 'Inicio', 'url': '/'},
        {'title': 'Carreras', 'url': reverse_lazy('carreras:lista')},
        {'title': 'Nueva Carrera', 'active': True}
    ]
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Nueva Carrera'
        context['button_text'] = 'Guardar'
        return context


class CarreraUpdateView(LoginRequiredMixin, BreadcrumbMixin, UpdateView):
    model = Carrera
    form_class = CarreraForm
    template_name = 'carreras/carrera_form.html'
    success_url = reverse_lazy('carreras:lista')
    
    def get_breadcrumbs(self):
        return [
            {'title': 'Inicio', 'url': '/'},
            {'title': 'Carreras', 'url': reverse_lazy('carreras:lista')},
            {'title': f'Editar {self.object.nombre}', 'active': True}
        ]
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Carrera'
        context['button_text'] = 'Actualizar'
        return context


@method_decorator(csrf_exempt, name='dispatch')
class CarreraDeleteView(LoginRequiredMixin, BreadcrumbMixin, BaseDetailView):
    """Vista API para eliminar una carrera mediante AJAX y SweetAlert2"""
    model = Carrera
    
    def post(self, request, *args, **kwargs):
        carrera = self.get_object()
        try:
            nombre = carrera.nombre
            carrera.delete()
            return JsonResponse({
                'success': True,
                'message': f'La carrera "{nombre}" ha sido eliminada correctamente.'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Error al eliminar la carrera: {str(e)}'
            }, status=500)
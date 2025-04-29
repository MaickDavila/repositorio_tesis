from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from django.views import View
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views.generic.detail import BaseDetailView

from gestion_tesis.models import Facultad
from gestion_tesis.forms import FacultadForm
from gestion_tesis.mixins import BaseMixin
from gestion_tesis.models.carrera import Carrera


class FacultadListView(BaseMixin, ListView):
    """Vista para listar facultades"""
    model = Facultad
    template_name = 'facultades/facultad_list.html'
    context_object_name = 'facultades'
    paginate_by = 10
    
    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Facultades', 'url': None, 'icon': 'fa-university'}
    ]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        # Filtrar por búsqueda si existe
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(nombre__icontains=search_query)
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        return context


class FacultadCreateView(BaseMixin, CreateView):
    """Vista para crear una nueva facultad"""
    model = Facultad
    form_class = FacultadForm
    template_name = 'facultades/facultad_form.html'
    success_url = reverse_lazy('facultades:lista')
    
    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Facultades', 'url': reverse_lazy('facultades:lista'), 'icon': 'fa-university'},
        {'title': 'Nueva Facultad', 'url': None, 'icon': 'fa-plus'}
    ]
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Nueva Facultad'
        context['button_text'] = 'Crear Facultad'
        context['is_create'] = True
        return context
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Facultad creada con éxito.')
        return response
        
    def form_invalid(self, form):
        messages.error(self.request, 'Error al crear la facultad. Por favor, revise los datos ingresados.')
        return super().form_invalid(form)


class FacultadUpdateView(BaseMixin, UpdateView):
    """Vista para actualizar una facultad existente"""
    model = Facultad
    form_class = FacultadForm
    template_name = 'facultades/facultad_form.html'
    success_url = reverse_lazy('facultades:lista')
    
    def get_breadcrumbs(self):
        facultad = self.get_object()
        return [
            {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
            {'title': 'Facultades', 'url': reverse_lazy('facultades:lista'), 'icon': 'fa-university'},
            {'title': f'Editar: {facultad.nombre}', 'url': None, 'icon': 'fa-edit'}
        ]
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Facultad'
        context['button_text'] = 'Actualizar Facultad'
        context['is_create'] = False
        return context
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Facultad actualizada con éxito.')
        return response
        
    def form_invalid(self, form):
        messages.error(self.request, 'Error al actualizar la facultad. Por favor, revise los datos ingresados.')
        return super().form_invalid(form)


@method_decorator(csrf_exempt, name='dispatch')
class FacultadDeleteView(BaseMixin, BaseDetailView):
    """Vista API para eliminar una facultad mediante AJAX y SweetAlert2"""
    model = Facultad
    
    def post(self, request, *args, **kwargs):
        facultad = self.get_object()
        try:
            nombre_facultad = str(facultad)
            facultad.delete()
            return JsonResponse({
                'success': True,
                'message': f'La facultad {nombre_facultad} ha sido eliminada con éxito.'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'No se pudo eliminar la facultad. {str(e)}'
            }, status=400)


class FacultadDetailView(BaseMixin, View):
    """Vista para ver detalles de una facultad"""
    
    def get_breadcrumbs(self):
        facultad_id = self.kwargs.get('pk')
        facultad = get_object_or_404(Facultad, pk=facultad_id)
        return [
            {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
            {'title': 'Facultades', 'url': reverse_lazy('facultades:lista'), 'icon': 'fa-university'},
            {'title': facultad.nombre, 'url': None, 'icon': 'fa-eye'}
        ]
        
    def get(self, request, pk):
        facultad = get_object_or_404(Facultad, pk=pk)
        # Obtener todas las carreras de la facultad usando la relación inversa
        carreras = facultad.carreras.all()
        return render(request, 'facultades/facultad_detail.html', {
            'facultad': facultad,
            'breadcrumbs': self.get_breadcrumbs(),
            'carreras': carreras
        })
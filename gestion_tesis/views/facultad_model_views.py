"""
Vistas para el modelo Facultad
"""
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.shortcuts import redirect

from gestion_tesis.models.facultad import Facultad
from gestion_tesis.forms.facultad_form import FacultadForm
from gestion_tesis.mixins import BaseMixin


class FacultadListView(BaseMixin, ListView):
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
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(nombre__icontains=search_query)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        return context


class FacultadDetailView(BaseMixin, DetailView):
    model = Facultad
    template_name = 'facultades/facultad_detail.html'
    context_object_name = 'facultad'

    def get_breadcrumbs(self):
        return [
            {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
            {'title': 'Facultades', 'url': reverse_lazy('facultades:lista'), 'icon': 'fa-university'},
            {'title': self.object.nombre, 'url': None, 'icon': 'fa-building'}
        ]


class FacultadCreateView(BaseMixin, CreateView):
    model = Facultad
    form_class = FacultadForm
    template_name = 'facultades/facultad_form.html'
    success_url = reverse_lazy('facultades:lista')

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Facultades', 'url': reverse_lazy('facultades:lista'), 'icon': 'fa-university'},
        {'title': 'Nueva Facultad', 'url': None, 'icon': 'fa-plus'}
    ]

    def form_valid(self, form):
        messages.success(self.request, 'Facultad creada exitosamente.')
        return super().form_valid(form)


class FacultadUpdateView(BaseMixin, UpdateView):
    model = Facultad
    form_class = FacultadForm
    template_name = 'facultades/facultad_form.html'
    success_url = reverse_lazy('facultades:lista')

    def get_breadcrumbs(self):
        return [
            {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
            {'title': 'Facultades', 'url': reverse_lazy('facultades:lista'), 'icon': 'fa-university'},
            {'title': f'Editar: {self.object.nombre}', 'url': None, 'icon': 'fa-edit'}
        ]

    def form_valid(self, form):
        messages.success(self.request, 'Facultad actualizada exitosamente.')
        return super().form_valid(form)


class FacultadDeleteView(BaseMixin, DeleteView):
    model = Facultad
    template_name = 'facultades/facultad_confirm_delete.html'
    success_url = reverse_lazy('facultades:lista')

    def get_breadcrumbs(self):
        return [
            {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
            {'title': 'Facultades', 'url': reverse_lazy('facultades:lista'), 'icon': 'fa-university'},
            {'title': 'Eliminar Facultad', 'url': None, 'icon': 'fa-trash'}
        ]

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Facultad eliminada exitosamente.')
        return super().delete(request, *args, **kwargs)


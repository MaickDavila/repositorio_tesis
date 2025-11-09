from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from django.views.generic.detail import BaseDetailView
from django.db.models import Count
from django.utils import timezone
from django.shortcuts import redirect
import json

from ..mixins.base_mixin import BaseMixin
from ..models.tesis import Tesis
from ..models.resumen import Resumen
from gestion_tesis.forms.tesis_form import TesisForm
from gestion_tesis.forms.resumen_form import ResumenFormSet
from ..models.autor import Autor
from ..models.facultad import Facultad
from ..models.tipo_tesis import TipoTesis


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
        {'title': 'Tesis', 'url': reverse_lazy(
            'tesis:lista'), 'icon': 'fa-book'},
        {'title': 'Nueva Tesis', 'url': None, 'icon': 'fa-plus'}
    ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Nueva Tesis'
        context['button_text'] = 'Guardar Tesis'
        context['is_create'] = True

        # Agregar formset de resúmenes
        if self.request.POST:
            context['resumen_formset'] = ResumenFormSet(self.request.POST)
        else:
            context['resumen_formset'] = ResumenFormSet()

        return context

    def form_valid(self, form):
        # Inicializar el formset con los datos POST
        resumen_formset = ResumenFormSet(self.request.POST)

        if form.is_valid() and resumen_formset.is_valid():
            # Guardar el formulario principal
            self.object = form.save()

            # Establecer la tesis en el formset y guardar
            resumen_formset.instance = self.object
            # Guardar todos los resúmenes (incluyendo los nuevos)
            # Django automáticamente ignora formularios vacíos
            instances = resumen_formset.save()

            # Contar solo los resúmenes guardados (no los eliminados)
            saved_count = len([inst for inst in instances if inst is not None])

            messages.success(
                self.request, f'Tesis registrada correctamente con {saved_count} resumen(es).')
            return redirect(self.get_success_url())
        else:
            if not resumen_formset.is_valid():
                for form_index, form_error in resumen_formset.errors.items():
                    for field, error_list in form_error.items():
                        for error in error_list:
                            messages.error(
                                self.request, f"Error en resumen {form_index + 1} - {field}: {error}")

            return self.form_invalid(form)

    def form_invalid(self, form):
        messages.error(
            self.request, 'Error al registrar la tesis. Por favor, revise los datos ingresados.')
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
            {'title': 'Inicio', 'url': reverse_lazy(
                'home'), 'icon': 'fa-home'},
            {'title': 'Tesis', 'url': reverse_lazy(
                'tesis:lista'), 'icon': 'fa-book'},
            {'title': f'Editar: {tesis.titulo}', 'url': None, 'icon': 'fa-edit'}
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Tesis'
        context['button_text'] = 'Actualizar Tesis'
        context['is_create'] = False

        # Agregar formset de resúmenes
        if self.request.POST:
            context['resumen_formset'] = ResumenFormSet(
                self.request.POST, instance=self.object)
        else:
            context['resumen_formset'] = ResumenFormSet(instance=self.object)

        return context

    def form_valid(self, form):
        # Inicializar el formset con los datos POST y la instancia
        resumen_formset = ResumenFormSet(
            self.request.POST, instance=self.object)

        if form.is_valid() and resumen_formset.is_valid():
            # Guardar el formulario principal
            self.object = form.save()

            # Guardar el formset de resúmenes
            resumen_formset.instance = self.object
            # Guardar todos los resúmenes (incluyendo los nuevos y actualizados)
            # Django automáticamente ignora formularios vacíos y procesa los marcados para DELETE
            instances = resumen_formset.save()

            # Contar solo los resúmenes guardados (no los eliminados)
            saved_count = len([inst for inst in instances if inst is not None])

            messages.success(
                self.request, f'Tesis actualizada correctamente con {saved_count} resumen(es).')
            return redirect(self.get_success_url())
        else:
            if not resumen_formset.is_valid():
                for form_index, form_error in resumen_formset.errors.items():
                    for field, error_list in form_error.items():
                        for error in error_list:
                            messages.error(
                                self.request, f"Error en resumen {form_index + 1} - {field}: {error}")

            return self.form_invalid(form)

    def form_invalid(self, form):
        messages.error(
            self.request, 'Error al actualizar la tesis. Por favor, revise los datos ingresados.')
        return super().form_invalid(form)


class TesisDetailView(BaseMixin, DetailView):
    """Vista para ver detalles de una tesis"""
    model = Tesis
    template_name = 'tesis/tesis_detail.html'
    context_object_name = 'tesis'

    def get_breadcrumbs(self):
        tesis = self.get_object()
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'home'), 'icon': 'fa-home'},
            {'title': 'Tesis', 'url': reverse_lazy(
                'tesis:lista'), 'icon': 'fa-book'},
            {'title': tesis.titulo, 'url': None, 'icon': 'fa-eye'}
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Agregar resúmenes
        context['resumenes'] = Resumen.objects.filter(tesis=self.object)
        return context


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


class TesisEstadisticasView(BaseMixin, ListView):
    """Vista para mostrar estadísticas de tesis"""
    model = Tesis
    template_name = 'tesis/tesis_estadisticas.html'
    context_object_name = 'tesis_list'

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Tesis', 'url': reverse_lazy(
            'tesis:lista'), 'icon': 'fa-book'},
        {'title': 'Estadísticas', 'url': None, 'icon': 'fa-chart-bar'}
    ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Total de tesis
        total_tesis = Tesis.objects.count()
        context['total_tesis'] = total_tesis

        # Total de autores
        total_autores = Autor.objects.count()
        context['total_autores'] = total_autores

        # Total de facultades
        total_facultades = Facultad.objects.count()
        context['total_facultades'] = total_facultades

        # Año actual
        anio_actual = timezone.now().year
        context['ano_actual'] = anio_actual

        # Tesis del año actual
        tesis_anio_actual = Tesis.objects.filter(
            anio_emision=anio_actual).count()
        context['tesis_ano_actual'] = tesis_anio_actual

        # Preparar datos para JSON
        datos = {}

        # Tesis por año (últimos 5 años)
        tesis_por_anio = {}
        for anio in range(anio_actual - 4, anio_actual + 1):
            tesis_por_anio[str(anio)] = Tesis.objects.filter(
                anio_emision=anio).count()
        datos['tesis_por_ano'] = tesis_por_anio

        # Tesis por facultad
        tesis_por_facultad = {}
        facultades = Facultad.objects.all()
        for facultad in facultades:
            tesis_por_facultad[facultad.nombre] = Tesis.objects.filter(
                facultad=facultad).count()
        datos['tesis_por_facultad'] = tesis_por_facultad

        # Tesis por estado
        tesis_por_estado = {
            'Pendiente': Tesis.objects.filter(estado='pendiente').count(),
            'Aprobada': Tesis.objects.filter(estado='aprobada').count(),
            'Observada': Tesis.objects.filter(estado='observada').count()
        }
        datos['tesis_por_estado'] = tesis_por_estado

        # Tesis por tipo
        tesis_por_tipo = {}
        tipos = TipoTesis.objects.all()
        for tipo in tipos:
            tesis_por_tipo[tipo.nombre] = Tesis.objects.filter(
                tipo=tipo).count()
        datos['tesis_por_tipo'] = tesis_por_tipo

        # Convertir a JSON para el template
        context['datos_json'] = json.dumps(datos)

        # Tesis más recientes
        context['tesis_recientes'] = Tesis.objects.all().order_by(
            '-fecha_creacion')[:10]

        return context

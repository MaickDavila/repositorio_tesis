from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views.generic.detail import BaseDetailView
from django.urls import reverse_lazy
from django.contrib import messages
import json

from gestion_tesis.mixins.base_mixin import BaseMixin
from gestion_tesis.models.asesor import Asesor
from gestion_tesis.forms.asesor_form import AsesorForm


class AsesorListView(BaseMixin, ListView):
    """Vista para listar asesores"""
    model = Asesor
    template_name = 'asesores/asesor_list.html'
    context_object_name = 'asesores'
    paginate_by = 10

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Asesores', 'url': None, 'icon': 'fa-user-tie'}
    ]

    def get_queryset(self):
        queryset = super().get_queryset()
        # Filtrar por búsqueda si existe
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                nombres__icontains=search_query
            ) | queryset.filter(
                apellidos__icontains=search_query
            ) | queryset.filter(
                dni__icontains=search_query
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        return context


class AsesorCreateView(BaseMixin, CreateView):
    """Vista para crear un nuevo asesor"""
    model = Asesor
    form_class = AsesorForm
    template_name = 'asesores/asesor_form.html'
    success_url = reverse_lazy('asesores:lista')

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Asesores', 'url': reverse_lazy(
            'asesores:lista'), 'icon': 'fa-user-tie'},
        {'title': 'Nuevo Asesor', 'url': None, 'icon': 'fa-plus'}
    ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Nuevo Asesor'
        context['button_text'] = 'Crear Asesor'
        context['is_create'] = True
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Asesor creado con éxito.')

        # Si se abrió desde una ventana popup, comunicar al padre y cerrar
        if self.request.GET.get('popup') == '1':
            from django.http import HttpResponse
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Asesor Creado</title>
            </head>
            <body>
                <script>
                    if (window.opener) {{
                        window.opener.postMessage({{
                            type: 'entity_created',
                            entityType: 'asesor',
                            entityId: {self.object.id},
                            entityName: '{self.object.full_name}'
                        }}, '*');
                        window.close();
                    }}
                </script>
                <p>Asesor creado exitosamente. Esta ventana se cerrará automáticamente.</p>
            </body>
            </html>
            """
            return HttpResponse(html)

        return response

    def form_invalid(self, form):
        messages.error(
            self.request, 'Error al crear el asesor. Por favor, revise los datos ingresados.')
        return super().form_invalid(form)


class AsesorUpdateView(BaseMixin, UpdateView):
    """Vista para actualizar un asesor existente"""
    model = Asesor
    form_class = AsesorForm
    template_name = 'asesores/asesor_form.html'
    success_url = reverse_lazy('asesores:lista')

    def get_breadcrumbs(self):
        asesor = self.get_object()
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'home'), 'icon': 'fa-home'},
            {'title': 'Asesores', 'url': reverse_lazy(
                'asesores:lista'), 'icon': 'fa-user-tie'},
            {'title': f'Editar: {asesor.nombres} {asesor.apellidos}',
                'url': None, 'icon': 'fa-edit'}
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Asesor'
        context['button_text'] = 'Actualizar Asesor'
        context['is_create'] = False
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Asesor actualizado con éxito.')
        return response

    def form_invalid(self, form):
        messages.error(
            self.request, 'Error al actualizar el asesor. Por favor, revise los datos ingresados.')
        return super().form_invalid(form)


@method_decorator(csrf_exempt, name='dispatch')
class AsesorDeleteView(BaseMixin, BaseDetailView):
    """Vista para eliminar un asesor"""
    model = Asesor

    def post(self, request, *args, **kwargs):
        asesor = self.get_object()
        try:
            nombre_asesor = f"{asesor.nombres} {asesor.apellidos}"
            asesor.delete()
            return JsonResponse({
                'success': True,
                'message': f'Asesor {nombre_asesor} eliminado correctamente.'
            })
        except Asesor.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Asesor no encontrado.'
            }, status=404)


class AsesorDetailView(BaseMixin, DetailView):
    """Vista para ver detalles de un asesor"""
    model = Asesor
    template_name = 'asesores/asesor_detail.html'
    context_object_name = 'asesor'

    def get_breadcrumbs(self):
        asesor = self.get_object()
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'home'), 'icon': 'fa-home'},
            {'title': 'Asesores', 'url': reverse_lazy(
                'asesores:lista'), 'icon': 'fa-user-tie'},
            {'title': f'Asesor: {asesor.nombres} {asesor.apellidos}',
                'url': None, 'icon': 'fa-eye'}
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        asesor = self.get_object()

        # Obtener las tesis asociadas al asesor
        tesis_list = asesor.tesis_asesoradas.all()
        context['tesis_count'] = tesis_list.count()
        context['tesis_list'] = tesis_list

        return context


@require_POST
def crear_asesor_ajax(request):
    data = json.loads(request.body)
    nombres = data.get('nombres')
    apellidos = data.get('apellidos')
    dni = data.get('dni')
    email = data.get('correo_electronico')

    # Validación básica
    if not all([nombres, apellidos, dni, email]):
        return JsonResponse({'success': False, 'message': 'Todos los campos son obligatorios'}, status=400)

    # Verificar si ya existe un asesor con ese DNI
    if Asesor.objects.filter(dni=dni).exists():
        return JsonResponse({'success': False, 'message': f'Ya existe un asesor con el DNI {dni}'}, status=400)

    # Crear nuevo asesor
    try:
        asesor = Asesor.objects.create(
            nombres=nombres,
            apellidos=apellidos,
            dni=dni,
            correo_electronico=email
        )
        return JsonResponse({
            'success': True,
            'message': 'Asesor creado correctamente',
            'asesor': {
                'id': asesor.id,
                'nombre_completo': f"{asesor.nombres} {asesor.apellidos}",
            }
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al crear asesor: {str(e)}'}, status=500)

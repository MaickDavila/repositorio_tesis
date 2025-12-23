from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
import json

from gestion_tesis.mixins.base_mixin import BaseMixin
from gestion_tesis.models.autor import Autor
from gestion_tesis.forms.autor_form import AutorForm
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.generic.detail import BaseDetailView


class AutorListView(BaseMixin, ListView):
    """Vista para listar autores"""
    model = Autor
    template_name = 'autores/autor_list.html'
    context_object_name = 'autores'
    paginate_by = 10

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Autores', 'url': None, 'icon': 'fa-user-graduate'}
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


class AutorCreateView(BaseMixin, CreateView):
    """Vista para crear un nuevo autor"""
    model = Autor
    form_class = AutorForm
    template_name = 'autores/autor_form.html'
    success_url = reverse_lazy('autores:lista')

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Autores', 'url': reverse_lazy(
            'autores:lista'), 'icon': 'fa-user-graduate'},
        {'title': 'Nuevo Autor', 'url': None, 'icon': 'fa-plus'}
    ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Nuevo Autor'
        context['button_text'] = 'Crear Autor'
        context['is_create'] = True
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Autor creado con éxito.')

        # Si se abrió desde una ventana popup, comunicar al padre y cerrar
        if self.request.GET.get('popup') == '1':
            from django.http import HttpResponse
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Autor Creado</title>
            </head>
            <body>
                <script>
                    if (window.opener) {{
                        window.opener.postMessage({{
                            type: 'entity_created',
                            entityType: 'autor',
                            entityId: {self.object.id},
                            entityName: '{self.object.full_name}'
                        }}, '*');
                        window.close();
                    }}
                </script>
                <p>Autor creado exitosamente. Esta ventana se cerrará automáticamente.</p>
            </body>
            </html>
            """
            return HttpResponse(html)

        return response

    def form_invalid(self, form):
        messages.error(
            self.request, 'Error al crear el autor. Por favor, revise los datos ingresados.')
        return super().form_invalid(form)


class AutorUpdateView(BaseMixin, UpdateView):
    """Vista para actualizar un autor existente"""
    model = Autor
    form_class = AutorForm
    template_name = 'autores/autor_form.html'
    success_url = reverse_lazy('autores:lista')

    def get_breadcrumbs(self):
        autor = self.get_object()
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'home'), 'icon': 'fa-home'},
            {'title': 'Autores', 'url': reverse_lazy(
                'autores:lista'), 'icon': 'fa-user-graduate'},
            {'title': f'Editar: {autor.nombres} {autor.apellidos}',
                'url': None, 'icon': 'fa-edit'}
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Autor'
        context['button_text'] = 'Actualizar Autor'
        context['is_create'] = False
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Autor actualizado con éxito.')
        return response

    def form_invalid(self, form):
        messages.error(
            self.request, 'Error al actualizar el autor. Por favor, revise los datos ingresados.')
        return super().form_invalid(form)


@method_decorator(csrf_exempt, name='dispatch')
class AutorDeleteView(BaseMixin, BaseDetailView):
    """Vista para eliminar una tesis"""
    model = Autor

    def post(self, request, *args, **kwargs):
        tesis = self.get_object()
        try:
            nombre_autor = f"{tesis.nombres} {tesis.apellidos}"
            tesis.delete()
            return JsonResponse({
                'success': True,
                'message': f'Autor {nombre_autor} eliminado correctamente.'
            })
        except Autor.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Autor no encontrado.'
            }, status=404)


class AutorDetailView(BaseMixin, DetailView):
    """Vista para ver detalles de un autor"""
    model = Autor
    template_name = 'autores/autor_detail.html'
    context_object_name = 'autor'

    def get_breadcrumbs(self):
        autor = self.get_object()
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'home'), 'icon': 'fa-home'},
            {'title': 'Autores', 'url': reverse_lazy(
                'autores:lista'), 'icon': 'fa-user-graduate'},
            {'title': f'Autor: {autor.nombres} {autor.apellidos}',
                'url': None, 'icon': 'fa-eye'}
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        autor = self.get_object()

        # Obtener las tesis asociadas al autor
        tesis_list = autor.tesis.all()
        context['tesis_count'] = tesis_list.count()
        context['tesis_list'] = tesis_list

        return context


@require_POST
def crear_autor_ajax(request):
    """Vista para crear un nuevo autor mediante AJAX"""
    data = json.loads(request.body)
    nombres = data.get('nombres')
    apellidos = data.get('apellidos')
    dni = data.get('dni')
    email = data.get('correo_electronico')

    # Validación básica
    if not all([nombres, apellidos, dni, email]):
        return JsonResponse({'success': False, 'message': 'Todos los campos son obligatorios'}, status=400)

    # Verificar si ya existe un autor con ese DNI
    if Autor.objects.filter(dni=dni).exists():
        return JsonResponse({'success': False, 'message': f'Ya existe un autor con el DNI {dni}'}, status=400)

    # Crear nuevo autor
    try:
        autor = Autor.objects.create(
            nombres=nombres,
            apellidos=apellidos,
            dni=dni,
            correo_electronico=email
        )
        return JsonResponse({
            'success': True,
            'message': 'Autor creado correctamente',
            'autor': {
                'id': autor.id,
                'nombre_completo': f"{autor.nombres} {autor.apellidos}",
            }
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al crear autor: {str(e)}'}, status=500)

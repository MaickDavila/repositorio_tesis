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
from gestion_tesis.models.jurado import Jurado
from gestion_tesis.forms.jurado_form import JuradoForm


class JuradoListView(BaseMixin, ListView):
    """Vista para listar jurados"""
    model = Jurado
    template_name = 'jurados/jurado_list.html'
    context_object_name = 'jurados'
    paginate_by = 12

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Jurados', 'url': None, 'icon': 'fa-gavel'}
    ]

    def get_queryset(self):
        queryset = super().get_queryset()

        # Filtrar por búsqueda general (nombre o apellido)
        q = self.request.GET.get('q', '')
        if q:
            queryset = queryset.filter(
                nombres__icontains=q
            ) | queryset.filter(
                apellidos__icontains=q
            )

        # Filtrar por DNI
        dni = self.request.GET.get('dni', '')
        if dni:
            queryset = queryset.filter(dni__icontains=dni)

        # Filtrar por correo electrónico
        email = self.request.GET.get('email', '')
        if email:
            queryset = queryset.filter(correo_electronico__icontains=email)

        return queryset.order_by('apellidos', 'nombres')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Pasar los parámetros de búsqueda al contexto
        context['q'] = self.request.GET.get('q', '')
        context['dni'] = self.request.GET.get('dni', '')
        context['email'] = self.request.GET.get('email', '')
        return context


class JuradoCreateView(BaseMixin, CreateView):
    """Vista para crear un nuevo jurado"""
    model = Jurado
    form_class = JuradoForm
    template_name = 'jurados/jurado_form.html'
    success_url = reverse_lazy('jurados:lista')

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Jurados', 'url': reverse_lazy(
            'jurados:lista'), 'icon': 'fa-gavel'},
        {'title': 'Nuevo Jurado', 'url': None, 'icon': 'fa-plus'}
    ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Nuevo Jurado'
        context['button_text'] = 'Crear Jurado'
        context['is_create'] = True
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Jurado creado con éxito.')

        # Si se abrió desde una ventana popup, comunicar al padre y cerrar
        if self.request.GET.get('popup') == '1':
            from django.http import HttpResponse
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Jurado Creado</title>
            </head>
            <body>
                <script>
                    if (window.opener) {{
                        window.opener.postMessage({{
                            type: 'entity_created',
                            entityType: 'jurado',
                            entityId: {self.object.id},
                            entityName: '{self.object.full_name}'
                        }}, '*');
                        window.close();
                    }}
                </script>
                <p>Jurado creado exitosamente. Esta ventana se cerrará automáticamente.</p>
            </body>
            </html>
            """
            return HttpResponse(html)

        return response

    def form_invalid(self, form):
        messages.error(
            self.request, 'Error al crear el jurado. Por favor, revise los datos ingresados.')
        return super().form_invalid(form)


class JuradoUpdateView(BaseMixin, UpdateView):
    """Vista para actualizar un jurado existente"""
    model = Jurado
    form_class = JuradoForm
    template_name = 'jurados/jurado_form.html'
    success_url = reverse_lazy('jurados:lista')

    def get_breadcrumbs(self):
        jurado = self.get_object()
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'home'), 'icon': 'fa-home'},
            {'title': 'Jurados', 'url': reverse_lazy(
                'jurados:lista'), 'icon': 'fa-gavel'},
            {'title': f'Editar: {jurado.nombres} {jurado.apellidos}',
                'url': None, 'icon': 'fa-edit'}
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Jurado'
        context['button_text'] = 'Actualizar Jurado'
        context['is_create'] = False
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Jurado actualizado con éxito.')
        return response

    def form_invalid(self, form):
        messages.error(
            self.request, 'Error al actualizar el jurado. Por favor, revise los datos ingresados.')
        return super().form_invalid(form)


@method_decorator(csrf_exempt, name='dispatch')
class JuradoDeleteView(BaseMixin, BaseDetailView):
    """Vista para eliminar un jurado"""
    model = Jurado

    def post(self, request, *args, **kwargs):
        jurado = self.get_object()
        try:
            nombre_jurado = f"{jurado.nombres} {jurado.apellidos}"
            jurado.delete()
            return JsonResponse({
                'success': True,
                'message': f'Jurado {nombre_jurado} eliminado correctamente.'
            })
        except Jurado.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Jurado no encontrado.'
            }, status=404)


class JuradoDetailView(BaseMixin, DetailView):
    """Vista para ver detalles de un jurado"""
    model = Jurado
    template_name = 'jurados/jurado_detail.html'
    context_object_name = 'jurado'

    def get_breadcrumbs(self):
        jurado = self.get_object()
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'home'), 'icon': 'fa-home'},
            {'title': 'Jurados', 'url': reverse_lazy(
                'jurados:lista'), 'icon': 'fa-gavel'},
            {'title': f'Jurado: {jurado.nombres} {jurado.apellidos}',
                'url': None, 'icon': 'fa-eye'}
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        jurado = self.get_object()

        # Obtener las tesis asociadas al jurado
        tesis_list = jurado.tesis_evaluadas.all()
        context['tesis_count'] = tesis_list.count()
        context['tesis_list'] = tesis_list

        return context


@require_POST
def crear_jurado_ajax(request):
    data = json.loads(request.body)
    nombres = data.get('nombres')
    apellidos = data.get('apellidos')
    email = data.get('correo_electronico')

    # Validación básica
    if not all([nombres, apellidos, email]):
        return JsonResponse({'success': False, 'message': 'Todos los campos son obligatorios'}, status=400)

    # Crear nuevo jurado
    try:
        jurado = Jurado.objects.create(
            nombres=nombres,
            apellidos=apellidos,
            correo_electronico=email
        )
        return JsonResponse({
            'success': True,
            'message': 'Jurado creado correctamente',
            'jurado': {
                'id': jurado.id,
                'nombre_completo': f"{jurado.nombres} {jurado.apellidos}",
            }
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al crear jurado: {str(e)}'}, status=500)

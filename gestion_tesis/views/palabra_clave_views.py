from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import HttpResponse

from gestion_tesis.mixins.base_mixin import BaseMixin
from gestion_tesis.models.palabra_clave import PalabraClave
from gestion_tesis.forms.palabra_clave_form import PalabraClaveForm


class PalabraClaveListView(BaseMixin, ListView):
    """Vista para listar palabras clave"""
    model = PalabraClave
    template_name = 'palabras_clave/palabra_clave_list.html'
    context_object_name = 'palabras_clave'
    paginate_by = 10

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {'title': 'Palabras Clave', 'url': None, 'icon': 'fa-tags'}
    ]

    def get_queryset(self):
        queryset = super().get_queryset()
        # Filtrar por búsqueda si existe
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                nombre__icontains=search_query
            ) | queryset.filter(
                descripcion__icontains=search_query
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        return context


class PalabraClaveCreateView(BaseMixin, CreateView):
    """Vista para crear una nueva palabra clave"""
    model = PalabraClave
    form_class = PalabraClaveForm
    template_name = 'palabras_clave/palabra_clave_form.html'
    success_url = reverse_lazy('palabras_clave:lista')

    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
        {
            'title': 'Palabras Clave',
            'url': reverse_lazy('palabras_clave:lista'),
            'icon': 'fa-tags'
        },
        {'title': 'Nueva Palabra Clave', 'url': None, 'icon': 'fa-plus'}
    ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Nueva Palabra Clave'
        context['button_text'] = 'Crear Palabra Clave'
        context['is_create'] = True
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            'Palabra clave creada con éxito.'
        )

        # Si se abrió desde una ventana popup, comunicar al padre y cerrar
        if self.request.GET.get('popup') == '1':
            from django.http import HttpResponse
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Palabra Clave Creada</title>
            </head>
            <body>
                <script>
                    if (window.opener) {{
                        window.opener.postMessage({{
                            type: 'entity_created',
                            entityType: 'palabra_clave',
                            entityId: {self.object.id},
                            entityName: '{self.object.nombre}'
                        }}, '*');
                        window.close();
                    }}
                </script>
                <p>Palabra clave creada exitosamente. Esta ventana se cerrará automáticamente.</p>
            </body>
            </html>
            """
            return HttpResponse(html)

        return response

    def form_invalid(self, form):
        messages.error(
            self.request,
            'Error al crear la palabra clave. '
            'Por favor, revise los datos ingresados.'
        )
        return super().form_invalid(form)


class PalabraClaveUpdateView(BaseMixin, UpdateView):
    """Vista para actualizar una palabra clave existente"""
    model = PalabraClave
    form_class = PalabraClaveForm
    template_name = 'palabras_clave/palabra_clave_form.html'
    success_url = reverse_lazy('palabras_clave:lista')

    def get_breadcrumbs(self):
        palabra_clave = self.get_object()
        return [
            {'title': 'Inicio', 'url': reverse_lazy(
                'home'), 'icon': 'fa-home'},
            {
                'title': 'Palabras Clave',
                'url': reverse_lazy('palabras_clave:lista'),
                'icon': 'fa-tags'
            },
            {
                'title': f'Editar: {palabra_clave.nombre}',
                'url': None,
                'icon': 'fa-edit'
            }
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Palabra Clave'
        context['button_text'] = 'Actualizar Palabra Clave'
        context['is_create'] = False
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            'Palabra clave actualizada con éxito.'
        )
        return response

    def form_invalid(self, form):
        messages.error(
            self.request,
            'Error al actualizar la palabra clave. '
            'Por favor, revise los datos ingresados.'
        )
        return super().form_invalid(form)

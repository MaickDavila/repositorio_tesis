from django.contrib.auth.mixins import LoginRequiredMixin
from .breadcrumb_mixin import BreadcrumbMixin


class BaseMixin(LoginRequiredMixin, BreadcrumbMixin):
    """
    Mixin base que combina la autenticación requerida y los breadcrumbs.
    
    Este mixin simplifica la implementación de vistas que requieren autenticación
    y desean mostrar breadcrumbs para mejorar la navegación.
    
    Para usarlo:
    1. Heredar de este mixin en lugar de usar LoginRequiredMixin y BreadcrumbMixin por separado
    2. Definir la propiedad breadcrumbs o el método get_breadcrumbs()
    
    Ejemplo:
    ```
    class MiVista(BaseMixin, ListView):
        breadcrumbs = [
            {'title': 'Inicio', 'url': reverse_lazy('home'), 'icon': 'fa-home'},
            {'title': 'Mi Sección', 'url': None, 'icon': 'fa-folder'}
        ]
    ```
    """
    
    # Configuración predeterminada para redirección en caso de no estar autenticado
    login_url = '/auth/login/'
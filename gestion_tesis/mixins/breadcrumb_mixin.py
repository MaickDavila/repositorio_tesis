from django.urls import resolve, reverse


class BreadcrumbMixin:
    """
    Mixin para agregar breadcrumbs a las vistas.
    
    Para usarlo:
    1. Agrega esta clase a tus vistas como mixin
    2. Define breadcrumbs como una propiedad o método en tu vista:
       breadcrumbs = [
           {'title': 'Inicio', 'url': reverse_lazy('home')},
           {'title': 'Autores', 'url': reverse_lazy('autores:lista')},
           {'title': 'Detalle de Autor', 'url': None}  # Para la página actual (sin URL)
       ]
    3. O sobreescribe get_breadcrumbs() para lógica más compleja
    """
    
    breadcrumbs = []
    
    def get_breadcrumbs(self):
        """
        Obtiene los breadcrumbs definidos en la vista.
        Sobreescribe este método para lógica más compleja.
        """
        return self.breadcrumbs
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['breadcrumbs'] = self.get_breadcrumbs()
        return context
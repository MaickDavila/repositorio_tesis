from django.views.generic import TemplateView
from gestion_tesis.models.tesis import Tesis
from gestion_tesis.models.autor import Autor


class ConsultaTesisPublicaView(TemplateView):
    """
    Vista pública para consultar el estado de las tesis por DNI del autor.
    No requiere autenticación.
    """
    template_name = 'tesis/consulta_publica.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        dni = self.request.GET.get('dni', '').strip()
        tesis_list = []
        autor = None
        error = None

        if dni:
            # Validar que el DNI tenga formato válido (8 dígitos)
            if not dni.isdigit() or len(dni) != 8:
                error = "El DNI debe contener exactamente 8 dígitos numéricos."
            else:
                # Buscar autor por DNI
                autor = Autor.get_by_dni(dni)

                if autor:
                    # Obtener todas las tesis del autor
                    tesis_list = Tesis.objects.filter(
                        autores=autor
                    ).order_by('-fecha_creacion')
                else:
                    error = (
                        f"No se encontraron tesis asociadas al DNI {dni}."
                    )

        context.update({
            'dni': dni,
            'tesis_list': tesis_list,
            'autor': autor,
            'error': error,
            'has_search': bool(dni),
        })
        return context

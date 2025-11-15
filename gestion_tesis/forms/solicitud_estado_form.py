"""
Formularios para gestionar el estado de las solicitudes
"""
from django import forms
from gestion_tesis.models import SolicitudTesis, SolicitudObservacion


class CambiarEstadoSolicitudForm(forms.Form):
    """
    Formulario para cambiar el estado de una solicitud
    """
    ESTADO_CHOICES = (
        ("aprobada", "Aprobar"),
        ("observada", "Observar"),
        ("rechazada", "Rechazar"),
        ("pendiente", "Marcar como Pendiente"),
    )

    nuevo_estado = forms.ChoiceField(
        choices=ESTADO_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'required': True
        }),
        label="Nuevo Estado"
    )
    observacion = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Ingrese una observación o comentario sobre el cambio de estado (opcional)'
        }),
        required=False,
        label="Observación o Comentario"
    )

    def __init__(self, *args, **kwargs):
        estado_actual = kwargs.pop('estado_actual', None)
        super().__init__(*args, **kwargs)
        
        # Filtrar opciones según el estado actual
        if estado_actual == 'aprobada':
            # Si ya está aprobada, solo permitir observarla o rechazarla
            self.fields['nuevo_estado'].choices = [
                ("observada", "Observar"),
                ("rechazada", "Rechazar"),
            ]
        elif estado_actual == 'rechazada':
            # Si está rechazada, permitir volver a pendiente o aprobar
            self.fields['nuevo_estado'].choices = [
                ("pendiente", "Marcar como Pendiente"),
                ("aprobada", "Aprobar"),
            ]


class SolicitudObservacionForm(forms.ModelForm):
    """
    Formulario para crear observaciones sobre una solicitud
    """
    class Meta:
        model = SolicitudObservacion
        fields = ['tipo', 'titulo', 'descripcion']
        widgets = {
            'tipo': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Título de la observación',
                'required': True
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Descripción detallada de la observación',
                'required': True
            }),
        }
        labels = {
            'tipo': 'Tipo de Observación',
            'titulo': 'Título',
            'descripcion': 'Descripción'
        }


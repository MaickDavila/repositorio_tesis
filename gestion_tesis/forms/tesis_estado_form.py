"""
Formularios para gestionar el estado de las tesis
"""
from django import forms
from gestion_tesis.models import Tesis, TesisObservacion


class CambiarEstadoTesisForm(forms.Form):
    """
    Formulario para cambiar el estado de una tesis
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


class TesisObservacionForm(forms.ModelForm):
    """
    Formulario para crear observaciones sobre una tesis
    """
    class Meta:
        model = TesisObservacion
        fields = ['titulo', 'descripcion', 'tipo']
        widgets = {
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
            'tipo': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
        }
        labels = {
            'titulo': 'Título',
            'descripcion': 'Descripción',
            'tipo': 'Tipo de observación'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tipo'].choices = [
            ('observacion', 'Observación'),
            ('correccion', 'Corrección'),
            ('aprobacion', 'Aprobación'),
            ('rechazo', 'Rechazo'),
        ]


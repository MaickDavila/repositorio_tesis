"""
Formularios para gestionar el estado de las solicitudes
"""
from django import forms
from gestion_tesis.models import SolicitudObservacion


class CambiarEstadoSolicitudForm(forms.Form):
    """
    Formulario para cambiar el estado de una solicitud
    """
    ESTADO_CHOICES = (
        ("recepcionado", "Recepcionar"),
        ("aprobada", "Aprobar"),
        ("observada", "Observar"),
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
            'placeholder': (
                'Ingrese una observación o comentario sobre el cambio '
                'de estado (opcional)'
            )
        }),
        required=False,
        label="Observación o Comentario"
    )

    def __init__(self, *args, **kwargs):
        estado_actual = kwargs.pop('estado_actual', None)
        super().__init__(*args, **kwargs)
        
        # Filtrar opciones según el estado actual
        if estado_actual == 'pendiente':
            # Si está pendiente, permitir recepcionar, aprobar u observar
            self.fields['nuevo_estado'].choices = [
                ("recepcionado", "Recepcionar"),
                ("aprobada", "Aprobar"),
                ("observada", "Observar"),
            ]
        elif estado_actual == 'recepcionado':
            # Si está recepcionado, permitir aprobar u observar
            self.fields['nuevo_estado'].choices = [
                ("aprobada", "Aprobar"),
                ("observada", "Observar"),
            ]
        elif estado_actual == 'aprobada':
            # Si ya está aprobada, solo permitir observarla
            self.fields['nuevo_estado'].choices = [
                ("observada", "Observar"),
            ]
        elif estado_actual == 'observada':
            # Si está observada, permitir volver a pendiente, recepcionar o aprobar
            self.fields['nuevo_estado'].choices = [
                ("pendiente", "Marcar como Pendiente"),
                ("recepcionado", "Recepcionar"),
                ("aprobada", "Aprobar"),
            ]


class SolicitudObservacionForm(forms.ModelForm):
    """
    Formulario para crear observaciones sobre una solicitud
    """
    captura_1 = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*',
        }),
        label="Captura de Pantalla 1",
        help_text="Opcional: Primera captura (JPG, PNG, GIF)"
    )
    captura_2 = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*',
        }),
        label="Captura de Pantalla 2",
        help_text="Opcional: Segunda captura (JPG, PNG, GIF)"
    )
    captura_3 = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*',
        }),
        label="Captura de Pantalla 3",
        help_text="Opcional: Tercera captura (JPG, PNG, GIF)"
    )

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

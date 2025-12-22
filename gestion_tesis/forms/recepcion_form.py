"""
Formularios específicos para el rol de recepción
"""
from django import forms


class RecepcionCambiarEstadoForm(forms.Form):
    """
    Formulario para que recepción cambie el estado de una solicitud.
    Solo puede marcar como recepcionado u observado.
    """
    ESTADO_CHOICES = (
        ("recepcionado", "Dar Visto Bueno (Recepcionado)"),
        ("observada", "Observar"),
    )

    nuevo_estado = forms.ChoiceField(
        choices=ESTADO_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'required': True
        }),
        label="Acción"
    )
    observacion = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': (
                'Ingrese una observación o comentario '
                '(opcional, recomendado si marca como observada)'
            )
        }),
        required=False,
        label="Observación o Comentario"
    )

    def __init__(self, *args, **kwargs):
        estado_actual = kwargs.pop('estado_actual', None)
        super().__init__(*args, **kwargs)

        # Solo permitir cambiar si está pendiente
        if estado_actual != 'pendiente':
            # Si no está pendiente, deshabilitar el formulario
            self.fields['nuevo_estado'].widget.attrs['disabled'] = True
            self.fields['observacion'].widget.attrs['disabled'] = True

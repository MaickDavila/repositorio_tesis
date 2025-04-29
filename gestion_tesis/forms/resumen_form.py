from django import forms
from django.forms import inlineformset_factory
from gestion_tesis.models.resumen import Resumen
from gestion_tesis.models.tesis import Tesis


class ResumenForm(forms.ModelForm):
    """
    Formulario para crear y editar resúmenes de tesis.
    """
    class Meta:
        model = Resumen
        fields = ['idioma', 'contenido']
        widgets = {
            'idioma': forms.Select(attrs={
                'class': 'form-control',
                'placeholder': 'Seleccione el idioma'
            }),
            'contenido': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el resumen de la tesis en este idioma',
                'rows': 6
            })
        }
    
    def __init__(self, *args, **kwargs):
        super(ResumenForm, self).__init__(*args, **kwargs)
        # Opciones predefinidas para los idiomas
        self.fields['idioma'].widget.choices = [
            ('', '-- Seleccione un idioma --'),
            ('español', 'Español'),
            ('inglés', 'Inglés'),
            ('portugués', 'Portugués'),
            ('francés', 'Francés'),
            ('alemán', 'Alemán'),
            ('italiano', 'Italiano'),
            ('otro', 'Otro')
        ]
        
        # Añadir clases adicionales
        self.fields['idioma'].widget.attrs.update({
            'class': 'form-control select2'
        })


# Formset para manejar múltiples resúmenes para una tesis
ResumenFormSet = inlineformset_factory(
    Tesis,
    Resumen,
    form=ResumenForm,
    extra=1,
    can_delete=True,
    min_num=0,
    validate_min=False
) 
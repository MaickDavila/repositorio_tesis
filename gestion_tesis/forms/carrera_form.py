from django import forms
from gestion_tesis.models.carrera import Carrera


class CarreraForm(forms.ModelForm):
    """Formulario para el modelo Carrera"""
    
    class Meta:
        model = Carrera
        fields = ['nombre', 'facultad']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de la carrera'
            }),
            'facultad': forms.Select(attrs={
                'class': 'form-control'
            })
        }
        error_messages = {
            'nombre': {
                'required': "El nombre de la carrera es obligatorio.",
                'max_length': "El nombre no puede tener más de 100 caracteres."
            },
            'facultad': {
                'required': "Debe seleccionar una facultad."
            }
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Opcionalmente podemos personalizar las opciones del campo facultad
        self.fields['facultad'].empty_label = "Seleccione una facultad"
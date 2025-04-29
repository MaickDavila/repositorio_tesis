from django import forms
from gestion_tesis.models import Facultad


class FacultadForm(forms.ModelForm):
    """Formulario para crear y editar facultades"""
    
    class Meta:
        model = Facultad
        fields = ['nombre']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de la facultad'
            })
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Añadir clases adicionales o personalizar los campos aquí
        self.fields['nombre'].label = "Nombre de la Facultad"
        self.fields['nombre'].help_text = "Ingrese el nombre completo de la facultad"
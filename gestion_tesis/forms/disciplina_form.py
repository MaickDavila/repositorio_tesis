from django import forms
from gestion_tesis.models.disciplina import Disciplina


class DisciplinaForm(forms.ModelForm):
    """Formulario para el modelo Disciplina"""
    
    class Meta:
        model = Disciplina
        fields = ['codigo', 'nombre', 'facultad', 'grado']
        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Código de la disciplina'
            }),
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de la disciplina'
            }),
            'facultad': forms.Select(attrs={
                'class': 'form-control'
            }),
            'grado': forms.Select(attrs={
                'class': 'form-control'
            })
        }
        error_messages = {
            'codigo': {
                'required': "El código de la disciplina es obligatorio.",
                'unique': "Ya existe una disciplina con este código.",
                'max_length': "El código no puede tener más de 20 caracteres."
            },
            'nombre': {
                'required': "El nombre de la disciplina es obligatorio.",
                'max_length': "El nombre no puede tener más de 100 caracteres."
            },
            'facultad': {
                'required': "Debe seleccionar una facultad."
            },
            'grado': {
                'required': "Debe seleccionar un grado académico."
            }
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Personalización de las opciones de los campos select
        self.fields['facultad'].empty_label = "Seleccione una facultad"
        self.fields['grado'].empty_label = "Seleccione un grado académico"
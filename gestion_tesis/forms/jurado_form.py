from django import forms
from gestion_tesis.models import Jurado

class JuradoForm(forms.ModelForm):
    """Formulario para crear y editar miembros del jurado"""
    
    class Meta:
        model = Jurado
        fields = ['nombres', 'apellidos', 'correo_electronico']
        widgets = {
            'nombres': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese nombres'}),
            'apellidos': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese apellidos'}),
            'correo_electronico': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese correo electrónico'}),
        }
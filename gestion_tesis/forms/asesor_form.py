from django import forms
from gestion_tesis.models import Asesor

class AsesorForm(forms.ModelForm):
    """Formulario para crear y editar asesores"""
    
    class Meta:
        model = Asesor
        fields = ['nombres', 'apellidos', 'dni', 'correo_electronico']
        widgets = {
            'nombres': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese nombres'}),
            'apellidos': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese apellidos'}),
            'dni': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese DNI'}),
            'correo_electronico': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese correo electrónico'}),
        }
        
    def clean_dni(self):
        """Validación del campo DNI"""
        dni = self.cleaned_data.get('dni')
        if dni:
            # Verificar que el DNI tenga 8 dígitos
            if not dni.isdigit() or len(dni) != 8:
                raise forms.ValidationError("El DNI debe contener 8 dígitos numéricos.")
                
            # Verificar si ya existe un asesor con este DNI (salvo que sea el mismo asesor en edición)
            if Asesor.objects.filter(dni=dni).exclude(id=self.instance.id if self.instance else None).exists():
                raise forms.ValidationError("Ya existe un asesor registrado con este DNI.")
        return dni
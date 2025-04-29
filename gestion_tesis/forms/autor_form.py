from django import forms
from gestion_tesis.models import Autor

class AutorForm(forms.ModelForm):
    """Formulario para crear y editar autores"""
    
    class Meta:
        model = Autor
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
                
            # Verificar si ya existe un autor con este DNI (salvo que sea el mismo autor en edición)
            if Autor.objects.filter(dni=dni).exclude(id=self.instance.id if self.instance else None).exists():
                raise forms.ValidationError("Ya existe un autor registrado con este DNI.")
        return dni
from django import forms
from gestion_tesis.models import PalabraClave


class PalabraClaveForm(forms.ModelForm):
    """Formulario para crear y editar palabras clave"""

    class Meta:
        model = PalabraClave
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Ingrese el nombre de la palabra clave',
                    'maxlength': '100'
                }
            ),
            'descripcion': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Descripción opcional de la palabra clave',
                    'rows': 3
                }
            ),
        }

    def clean_nombre(self):
        """Validación del campo nombre"""
        nombre = self.cleaned_data.get('nombre')
        if nombre:
            # Verificar si ya existe una palabra clave con este nombre
            # (case-insensitive, salvo que sea la misma en edición)
            existing = PalabraClave.objects.filter(  # pylint: disable=no-member
                nombre__iexact=nombre
            ).exclude(
                id=self.instance.id if self.instance else None
            )
            if existing.exists():
                raise forms.ValidationError(
                    f"Ya existe una palabra clave con el nombre '{nombre}'."
                )
        return nombre

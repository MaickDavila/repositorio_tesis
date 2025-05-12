from django import forms
from gestion_tesis.models import Jurado


class JuradoForm(forms.ModelForm):
    """Formulario para crear y editar miembros del jurado"""

    class Meta:
        model = Jurado
        fields = ["nombres", "apellidos", "dni", "correo_electronico"]
        widgets = {
            "nombres": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ingrese nombres"}
            ),
            "apellidos": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ingrese apellidos"}
            ),
            "dni": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ingrese DNI (opcional)"}
            ),
            "correo_electronico": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ingrese correo electrónico",
                }
            ),
        }

    def clean_dni(self):
        """Validación del campo DNI"""
        dni = self.cleaned_data.get("dni")
        if dni:
            # Verificar que el DNI tenga 8 dígitos
            if not dni.isdigit() or len(dni) != 8:
                raise forms.ValidationError("El DNI debe contener 8 dígitos numéricos.")

            # Verificar si ya existe un jurado con este DNI (salvo que sea el mismo jurado en edición)
            if (
                Jurado.objects.filter(dni=dni)
                .exclude(id=self.instance.id if self.instance else None)
                .exists()
            ):
                raise forms.ValidationError(
                    "Ya existe un jurado registrado con este DNI."
                )
        return dni

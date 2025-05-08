from django import forms
import re
from gestion_tesis.models import Asesor


class AsesorForm(forms.ModelForm):
    """Formulario para crear y editar asesores"""

    class Meta:
        model = Asesor
        fields = ["nombres", "apellidos", "dni", "correo_electronico", "orcid"]
        widgets = {
            "nombres": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ingrese nombres"}
            ),
            "apellidos": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ingrese apellidos"}
            ),
            "dni": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ingrese DNI"}
            ),
            "correo_electronico": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ingrese correo electrónico",
                }
            ),
            "orcid": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Formato: 0000-0000-0000-0000",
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

            # Verificar si ya existe un asesor con este DNI (salvo que sea el mismo asesor en edición)
            if (
                Asesor.objects.filter(dni=dni)
                .exclude(id=self.instance.id if self.instance else None)
                .exists()
            ):
                raise forms.ValidationError(
                    "Ya existe un asesor registrado con este DNI."
                )
        return dni

    def clean_orcid(self):
        """Validación del campo ORCID"""
        orcid = self.cleaned_data.get("orcid")
        if orcid:
            # Eliminar espacios y verificar formato
            orcid = orcid.strip().replace(" ", "")

            # Formato básico: 0000-0000-0000-0000 o 0000000000000000
            if not re.match(r"^(\d{4}-\d{4}-\d{4}-\d{4}|\d{16})$", orcid):
                raise forms.ValidationError(
                    "El ORCID debe tener el formato 0000-0000-0000-0000 o 16 dígitos sin separadores."
                )

            # Si el usuario ingresó sin guiones, formatearlo con guiones
            if len(orcid) == 16 and "-" not in orcid:
                orcid = f"{orcid[0:4]}-{orcid[4:8]}-{orcid[8:12]}-{orcid[12:16]}"

        return orcid

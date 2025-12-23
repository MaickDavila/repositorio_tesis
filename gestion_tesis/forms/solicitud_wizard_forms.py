"""
Formularios para el wizard de creación de solicitudes en 3 pasos
"""
from django import forms
from gestion_tesis.models import Autor, Asesor, Jurado


class Paso1DocumentosForm(forms.Form):
    """Formulario para el Paso 1: Subida de documentos"""

    tesis_pdf = forms.FileField(
        label="PDF de la Tesis",
        help_text="Documento PDF de la tesis completa",
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'application/pdf'
        }),
        required=False  # Se valida manualmente considerando la sesión
    )

    formulario_autorizacion_pdf = forms.FileField(
        label="Formulario de Autorización (PDF)",
        help_text="Formulario de autorización en formato PDF",
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'application/pdf'
        }),
        required=False  # Se valida manualmente considerando la sesión
    )

    constancia_similitud_pdf = forms.FileField(
        label="Constancia de Similitud (PDF)",
        help_text="Constancia de similitud en formato PDF",
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'application/pdf'
        }),
        required=False  # Se valida manualmente considerando la sesión
    )

    acta_conformidad_pdf = forms.FileField(
        label="Acta de Conformidad (PDF)",
        help_text="Acta de conformidad en formato PDF",
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'application/pdf'
        }),
        required=False  # Se valida manualmente considerando la sesión
    )

    dni_pdf = forms.FileField(
        label="DNI (PDF)",
        help_text="Documento de identidad (DNI) en formato PDF",
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'application/pdf'
        }),
        required=False
    )

    oficio_pdf = forms.FileField(
        label="Oficio (PDF)",
        help_text="Oficio en formato PDF",
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'application/pdf'
        }),
        required=False
    )

    def __init__(self, *args, documentos_sesion=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.documentos_sesion = documentos_sesion or {}

    def clean(self):
        cleaned_data = super().clean()

        # Campos requeridos
        campos_requeridos = {
            'tesis_pdf': 'PDF de la Tesis',
            'formulario_autorizacion_pdf': 'Formulario de Autorización',
            'constancia_similitud_pdf': 'Constancia de Similitud',
            'acta_conformidad_pdf': 'Acta de Conformidad'
        }

        # Validar que cada campo requerido tenga un archivo nuevo O esté en la sesión
        for field_name, field_label in campos_requeridos.items():
            archivo_nuevo = cleaned_data.get(field_name)
            archivo_sesion = self.documentos_sesion.get(field_name)

            if not archivo_nuevo and not archivo_sesion:
                self.add_error(
                    field_name,
                    f'{field_label} es requerido. Por favor, sube el archivo.'
                )

        return cleaned_data


class Paso2MetadatosForm(forms.Form):
    """Formulario para el Paso 2: Metadatos extraídos (editables)"""

    titulo = forms.CharField(
        label="Título de la Tesis",
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Título de la tesis',
            'required': True
        })
    )

    anio_emision = forms.IntegerField(
        label="Año de Emisión",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Año de emisión',
            'min': 1900,
            'max': 2100,
            'required': True
        })
    )

    # Campos editables para autores, asesores y jurados
    autores = forms.ModelMultipleChoiceField(
        label="Autores",
        queryset=Autor.objects.all().order_by('apellidos', 'nombres'),
        required=False,
        widget=forms.SelectMultiple(attrs={
            'class': 'form-control select2',
            'data-placeholder': 'Seleccione los autores',
            'data-tags': 'true',
            'data-allow-clear': 'true'
        })
    )

    asesores = forms.ModelMultipleChoiceField(
        label="Asesores",
        queryset=Asesor.objects.all().order_by('apellidos', 'nombres'),
        required=False,
        widget=forms.SelectMultiple(attrs={
            'class': 'form-control select2',
            'data-placeholder': 'Seleccione los asesores',
            'data-tags': 'true',
            'data-allow-clear': 'true'
        })
    )

    jurados = forms.ModelMultipleChoiceField(
        label="Jurados",
        queryset=Jurado.objects.all().order_by('apellidos', 'nombres'),
        required=False,
        widget=forms.SelectMultiple(attrs={
            'class': 'form-control select2',
            'data-placeholder': 'Seleccione los jurados',
            'data-tags': 'true',
            'data-allow-clear': 'true'
        })
    )

    # Campo para almacenar todos los metadatos en JSON
    metadatos_json = forms.CharField(
        widget=forms.HiddenInput(),
        required=False
    )


class Paso3ConfirmacionForm(forms.Form):
    """Formulario para el Paso 3: Confirmación (solo lectura)"""
    pass

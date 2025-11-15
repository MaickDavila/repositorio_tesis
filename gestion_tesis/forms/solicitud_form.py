"""
Formulario para crear y editar solicitudes de tesis
"""
from django import forms
from gestion_tesis.models import SolicitudTesis, Facultad
from gestion_tesis.utils.role_utils import get_user_facultad


class SolicitudTesisForm(forms.ModelForm):
    """
    Formulario para crear y editar solicitudes de tesis
    """
    
    class Meta:
        model = SolicitudTesis
        fields = ['titulo', 'anio_emision', 'facultad', 'tesis_pdf', 
                  'formulario_autorizacion_pdf', 'constancia_similitud_pdf', 
                  'acta_conformidad_pdf']
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Título de la tesis',
                'required': True
            }),
            'anio_emision': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Año de emisión',
                'min': '1900',
                'max': '2100',
                'required': True
            }),
            'facultad': forms.Select(attrs={
                'class': 'form-control select2',
                'data-placeholder': 'Seleccione una facultad',
                'required': True
            }),
            'tesis_pdf': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'application/pdf',
                'required': True
            }),
            'formulario_autorizacion_pdf': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'application/pdf',
                'required': True
            }),
            'constancia_similitud_pdf': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'application/pdf',
                'required': True
            }),
            'acta_conformidad_pdf': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'application/pdf',
                'required': True
            }),
        }
        labels = {
            'titulo': 'Título de la Tesis',
            'anio_emision': 'Año de Emisión',
            'facultad': 'Facultad',
            'tesis_pdf': 'PDF de la Tesis',
            'formulario_autorizacion_pdf': 'Formulario de Autorización (PDF)',
            'constancia_similitud_pdf': 'Constancia de Similitud (PDF)',
            'acta_conformidad_pdf': 'Acta de Conformidad (PDF)',
        }
        help_texts = {
            'tesis_pdf': 'Documento PDF de la tesis completa',
            'formulario_autorizacion_pdf': 'Formulario de autorización en formato PDF',
            'constancia_similitud_pdf': 'Constancia de similitud en formato PDF',
            'acta_conformidad_pdf': 'Acta de conformidad en formato PDF',
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Si el usuario tiene una facultad asignada, asignarla automáticamente y ocultarla
        if user:
            user_facultad = get_user_facultad(user)
            if user_facultad:
                # Asignar la facultad del usuario como valor inicial
                self.fields['facultad'].initial = user_facultad
                # Ocultar completamente el campo (se asignará automáticamente)
                self.fields['facultad'].widget = forms.HiddenInput()
        
        # Si es una edición y la solicitud no puede editarse, hacer los campos readonly
        if self.instance and self.instance.pk:
            if not self.instance.puede_editarse():
                for field in self.fields.values():
                    field.widget.attrs['readonly'] = True
                    field.widget.attrs['disabled'] = True


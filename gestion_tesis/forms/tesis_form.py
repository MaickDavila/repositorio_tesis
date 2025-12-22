from django import forms
from gestion_tesis.models.tesis import Tesis
from gestion_tesis.models.autor import Autor
from gestion_tesis.models.asesor import Asesor
from gestion_tesis.models.jurado import Jurado
from gestion_tesis.models.disciplina import Disciplina
from gestion_tesis.models.nivel import Nivel
from gestion_tesis.models.tipo_tesis import TipoTesis
from gestion_tesis.models.carrera import Carrera
from gestion_tesis.models.facultad import Facultad
from gestion_tesis.models.grado import Grado
from gestion_tesis.models.tipo_acceso_tesis import TipoAccesoTesis
from gestion_tesis.models.licencia import Licencia
from gestion_tesis.models.tipo_publicacion import TipoPublicacion
from gestion_tesis.models.palabra_clave import PalabraClave


class TesisForm(forms.ModelForm):
    """
    Formulario para crear y editar una tesis.
    La funcionalidad para añadir resúmenes está implementada a través de formsets
    en las vistas correspondientes.
    """

    class Meta:
        model = Tesis
        fields = [
            "titulo",
            "anio_emision",
            "handle",
            "autores",
            "asesores",
            "jurados",
            "disciplina",
            "nivel",
            "tipo",
            "facultad",
            "grado",
            "tesis_pdf",
            "formulario_autorizacion_pdf",
            "constancia_similitud_pdf",
            "acta_conformidad_pdf",
            "estado",
            "tipo_acceso",
            "licencia",
            "tipo_publicacion",
            "ocde",
            "coleccion",
            "palabras_clave",
        ]
        widgets = {
            "titulo": forms.TextInput(
                attrs={"class": "form-control",
                       "placeholder": "Título de la tesis", "required": True}
            ),
            "anio_emision": forms.NumberInput(
                attrs={"class": "form-control",
                       "placeholder": "Año de emisión", "required": True}
            ),
            "handle": forms.URLInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "http://hdl.handle.net/123456/789",
                    "required": False
                }
            ),
            "autores": forms.SelectMultiple(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione los autores",
                    "required": True
                }
            ),
            "asesores": forms.SelectMultiple(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione los asesores",
                    "required": True
                }
            ),
            "jurados": forms.SelectMultiple(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione los jurados",
                    "required": True
                }
            ),
            "disciplina": forms.Select(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione una disciplina",
                    "required": True
                }
            ),
            "nivel": forms.Select(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione un nivel",
                    "required": True
                }
            ),
            "tipo": forms.Select(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione un tipo de tesis",
                    "required": True
                }
            ),
            "facultad": forms.Select(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione una facultad",
                    "required": True
                }
            ),
            "grado": forms.Select(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione un grado",
                    "required": True
                }
            ),
            "tesis_pdf": forms.FileInput(
                attrs={"class": "form-control",
                       "accept": "application/pdf"}
            ),
            "formulario_autorizacion_pdf": forms.FileInput(
                attrs={"class": "form-control",
                       "accept": "application/pdf"}
            ),
            "constancia_similitud_pdf": forms.FileInput(
                attrs={"class": "form-control",
                       "accept": "application/pdf"}
            ),
            "acta_conformidad_pdf": forms.FileInput(
                attrs={"class": "form-control",
                       "accept": "application/pdf"}
            ),
            "estado": forms.Select(attrs={"class": "form-control select2"}),
            "tipo_acceso": forms.Select(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione el tipo de acceso",
                    "required": True
                }
            ),
            "licencia": forms.Select(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione la licencia",
                    "required": True
                }
            ),
            "tipo_publicacion": forms.Select(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione el tipo de publicación",
                    "required": True
                }
            ),
            "ocde": forms.Select(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione el OCDE",
                    "required": True
                }
            ),
            "coleccion": forms.Select(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione la colección",
                    "required": True
                }
            ),
            "palabras_clave": forms.SelectMultiple(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione o busque palabras clave",
                    "required": False,
                    "data-tags": "true",
                    "data-allow-clear": "true"
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super(TesisForm, self).__init__(*args, **kwargs)
        # Hacer algunos campos opcionales
        self.fields["estado"].required = False
        self.fields["tipo_acceso"].required = False
        self.fields["licencia"].required = False
        self.fields["tipo_publicacion"].required = False
        self.fields["handle"].required = False
        self.fields["palabras_clave"].required = False

        # mostrar solo los tipos de publicacion que son visibles
        self.fields["tipo_publicacion"].queryset = TipoPublicacion.get_actives()

        # Configurar queryset de palabras clave (ordenadas por nombre)
        self.fields["palabras_clave"].queryset = PalabraClave.objects.all().order_by(
            'nombre')

        # Configurar campos de archivo
        pdf_fields = [
            "tesis_pdf",
            "formulario_autorizacion_pdf",
            "constancia_similitud_pdf",
            "acta_conformidad_pdf",
        ]

        # Si es una edición, los documentos ya cargados no deberían ser obligatorios
        if self.instance and self.instance.pk:
            for field_name in pdf_fields:
                if getattr(self.instance, field_name):
                    self.fields[field_name].required = False
                else:
                    self.fields[field_name].widget.attrs['required'] = True
        else:
            # En creación, todos los PDFs son obligatorios
            for field_name in pdf_fields:
                self.fields[field_name].required = True
                self.fields[field_name].widget.attrs['required'] = True

        # Añadir clases adicionales para los campos de archivo
        for field_name in pdf_fields:
            self.fields[field_name].widget.attrs.update(
                {"class": "form-control file-upload-input", "data-preview": "true"}
            )

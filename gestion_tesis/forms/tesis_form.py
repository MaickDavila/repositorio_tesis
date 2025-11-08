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
            "autores",
            "asesores",
            "jurados",
            "disciplina",
            "nivel",
            "tipo",
            "facultad",
            "escuela",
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
            "escuela": forms.Select(
                attrs={
                    "class": "form-control select2",
                    "data-placeholder": "Seleccione una escuela",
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
                       "accept": "application/pdf", "required": True}
            ),
            "formulario_autorizacion_pdf": forms.FileInput(
                attrs={"class": "form-control",
                       "accept": "application/pdf", "required": True}
            ),
            "constancia_similitud_pdf": forms.FileInput(
                attrs={"class": "form-control",
                       "accept": "application/pdf", "required": True}
            ),
            "acta_conformidad_pdf": forms.FileInput(
                attrs={"class": "form-control",
                       "accept": "application/pdf", "required": True}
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
        }

    def __init__(self, *args, **kwargs):
        super(TesisForm, self).__init__(*args, **kwargs)
        # Hacer algunos campos opcionales
        self.fields["estado"].required = False
        self.fields["tipo_acceso"].required = False
        self.fields["licencia"].required = False
        self.fields["tipo_publicacion"].required = False
        # mostrar solo los tipos de publicacion que son visibles
        self.fields["tipo_publicacion"].queryset = TipoPublicacion.get_actives()

        # Añadir clases adicionales para los campos de archivo
        for field_name in [
            "tesis_pdf",
            "formulario_autorizacion_pdf",
            "constancia_similitud_pdf",
            "acta_conformidad_pdf",
        ]:
            self.fields[field_name].widget.attrs.update(
                {"class": "form-control file-upload-input", "data-preview": "true"}
            )

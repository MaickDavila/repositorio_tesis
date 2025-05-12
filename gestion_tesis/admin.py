from django.contrib import admin
from .models import (
    Autor,
    Asesor,
    Jurado,
    Disciplina,
    Nivel,
    TipoTesis,
    Facultad,
    Grado,
    Tesis,
    Resumen,
    Exportacion,
    TesisExportada,
    TipoAccesoTesis,
    Licencia,
    OCDE,
    Coleccion,
    TipoPublicacion,
    Escuela,
)


@admin.register(Autor)
class AutorAdmin(admin.ModelAdmin):
    list_display = ("apellidos", "nombres", "dni")
    search_fields = ("nombres", "apellidos", "dni")


@admin.register(Asesor)
class AsesorAdmin(admin.ModelAdmin):
    list_display = ("apellidos", "nombres", "dni")
    search_fields = ("nombres", "apellidos", "dni")


@admin.register(Jurado)
class JuradoAdmin(admin.ModelAdmin):
    list_display = ("apellidos", "nombres")
    search_fields = ("nombres", "apellidos")


@admin.register(Disciplina)
class DisciplinaAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre")
    search_fields = ("codigo", "nombre")


@admin.register(Nivel)
class NivelAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)


@admin.register(TipoTesis)
class TipoTesisAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)


@admin.register(Escuela)
class EscuelaAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)


@admin.register(Facultad)
class FacultadAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)


@admin.register(Grado)
class GradoAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)


class ResumenInline(admin.TabularInline):
    model = Resumen
    extra = 1


@admin.register(Tesis)
class TesisAdmin(admin.ModelAdmin):
    list_display = ("titulo", "anio_emision", "estado", "fecha_creacion")
    list_filter = (
        "anio_emision",
        "estado",
        "nivel",
        "facultad",
        "escuela",
        "disciplina",
        "tipo",
        "grado",
        "tipo_acceso",
        "licencia",
    )
    search_fields = ("titulo",)
    filter_horizontal = ("autores", "asesores", "jurados")
    date_hierarchy = "fecha_creacion"
    inlines = [ResumenInline]
    fieldsets = (
        ("Información básica", {"fields": ("titulo", "anio_emision")}),
        (
            "Clasificación",
            {"fields": ("disciplina", "nivel", "tipo", "escuela", "facultad", "grado")},
        ),
        ("Personas", {"fields": ("autores", "asesores", "jurados")}),
        (
            "Archivos",
            {
                "fields": (
                    "tesis_pdf",
                    "formulario_autorizacion_pdf",
                    "constancia_similitud_pdf",
                    "acta_conformidad_pdf",
                )
            },
        ),
        ("Estado y Acceso", {"fields": ("estado", "tipo_acceso", "licencia")}),
    )


@admin.register(Resumen)
class ResumenAdmin(admin.ModelAdmin):
    list_display = ("tesis", "idioma")
    list_filter = ("idioma",)
    search_fields = ("tesis__titulo", "contenido")


@admin.register(Exportacion)
class ExportacionAdmin(admin.ModelAdmin):
    list_display = ("nombre_archivo", "fecha_exportacion", "cantidad_tesis")
    list_filter = ("fecha_exportacion",)
    search_fields = ("nombre_archivo",)


@admin.register(TesisExportada)
class TesisExportadaAdmin(admin.ModelAdmin):
    list_display = ("tesis", "exportacion", "fecha_exportacion")
    list_filter = ("exportacion__fecha_exportacion",)
    search_fields = ("tesis__titulo", "exportacion__nombre_archivo")


@admin.register(TipoAccesoTesis)
class TipoAccesoTesisAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)


@admin.register(Licencia)
class LicenciaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "url")
    search_fields = ("nombre", "url")


@admin.register(OCDE)
class OCDEAdmin(admin.ModelAdmin):
    list_display = ("codigo", "campos", "uri")
    search_fields = ("codigo", "campos", "uri")
    ordering = ("codigo",)


@admin.register(Coleccion)
class ColeccionAdmin(admin.ModelAdmin):
    list_display = ("nivel", "tipo_tesis", "codigo_disciplina", "descripcion", "uri")
    search_fields = ("nivel", "tipo_tesis", "codigo_disciplina", "descripcion", "uri")
    list_filter = ("nivel", "tipo_tesis", "codigo_disciplina")


@admin.register(TipoPublicacion)
class TipoPublicacionAdmin(admin.ModelAdmin):
    list_display = ("tipo", "url")
    search_fields = ("tipo", "url")
    ordering = ("tipo",)

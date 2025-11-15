from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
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
    PerfilUsuario,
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


# Admin personalizado para PerfilUsuario
class PerfilUsuarioInline(admin.StackedInline):
    """Inline para editar el perfil de usuario"""
    model = PerfilUsuario
    can_delete = False
    verbose_name_plural = "Perfil de Usuario"
    fields = ('facultad',)
    fk_name = 'usuario'


# Desregistrar el admin por defecto de User
admin.site.unregister(User)


# Registrar User con admin personalizado
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin personalizado para User con gestión de roles y facultad"""
    inlines = (PerfilUsuarioInline,)
    
    def get_inline_instances(self, request, obj=None):
        """Mostrar el inline solo si el usuario existe o se está creando"""
        if obj is None:
            return []
        return super().get_inline_instances(request, obj)
    
    def get_form(self, request, obj=None, **kwargs):
        """Personalizar el formulario para mostrar información de roles"""
        form = super().get_form(request, obj, **kwargs)
        return form
    
    def grupos_display(self, obj):
        """Muestra los grupos (roles) del usuario"""
        grupos = obj.groups.all()
        if grupos:
            return ", ".join([g.name for g in grupos])
        return "Sin roles"
    grupos_display.short_description = "Roles"
    
    def facultad_display(self, obj):
        """Muestra la facultad del usuario si tiene perfil"""
        try:
            perfil = obj.perfil
            if perfil.facultad:
                return perfil.facultad.nombre
            return "-"
        except PerfilUsuario.DoesNotExist:
            return "-"
    facultad_display.short_description = "Facultad"
    
    def get_list_display(self, request):
        """Agregar campos personalizados a la lista"""
        list_display = list(super().get_list_display(request))
        # Insertar después de 'username'
        if 'username' in list_display:
            idx = list_display.index('username')
            list_display.insert(idx + 1, 'grupos_display')
            list_display.insert(idx + 2, 'facultad_display')
        else:
            list_display.extend(['grupos_display', 'facultad_display'])
        return list_display
    
    def save_model(self, request, obj, form, change):
        """Guardar el usuario y crear/actualizar el perfil"""
        super().save_model(request, obj, form, change)
        # Asegurar que existe el perfil
        PerfilUsuario.objects.get_or_create(usuario=obj)
    
    def save_formset(self, request, form, formset, change):
        """Guardar el inline del perfil"""
        instances = formset.save(commit=False)
        for instance in instances:
            # Si el usuario tiene rol 'facultad', validar que tenga facultad asignada
            if instance.usuario.groups.filter(name='facultad').exists():
                if not instance.facultad:
                    from django.contrib import messages
                    messages.warning(
                        request,
                        f"El usuario {instance.usuario.username} tiene el rol 'facultad' pero no tiene una facultad asignada. "
                        "Por favor, asigne una facultad en el perfil."
                    )
            instance.save()
        formset.save_m2m()


@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    """Admin para gestionar perfiles de usuario directamente"""
    list_display = ('usuario', 'facultad', 'tiene_facultad')
    list_filter = ('facultad',)
    search_fields = ('usuario__username', 'usuario__email', 'facultad__nombre')
    raw_id_fields = ('usuario',)
    
    def tiene_facultad(self, obj):
        """Indica si el usuario tiene facultad asignada"""
        if obj.facultad:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: red;">✗</span>')
    tiene_facultad.short_description = "Tiene Facultad"

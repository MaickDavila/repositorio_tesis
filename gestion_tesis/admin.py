from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from django.urls import reverse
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
    SolicitudTesis,
    SolicitudHistorialEstado,
    SolicitudObservacion,
    SolicitudObservacionCaptura,
    PalabraClave,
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
            {"fields": ("disciplina", "nivel", "tipo",
                        "escuela", "facultad", "grado")},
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
    list_display = ("nivel", "tipo_tesis",
                    "codigo_disciplina", "descripcion", "uri")
    search_fields = ("nivel", "tipo_tesis",
                     "codigo_disciplina", "descripcion", "uri")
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


# Inlines para SolicitudTesis
class SolicitudHistorialEstadoInline(admin.TabularInline):
    """Inline para mostrar el historial de cambios de estado"""
    model = SolicitudHistorialEstado
    extra = 0
    readonly_fields = (
        'estado_anterior',
        'estado_nuevo',
        'usuario',
        'fecha_cambio',
        'observacion'
    )
    can_delete = False
    verbose_name = "Cambio de Estado"
    verbose_name_plural = "Historial de Cambios de Estado"

    def has_add_permission(self, request, obj=None):
        """No permitir agregar desde el admin, solo ver"""
        return False


class SolicitudObservacionCapturaInline(admin.TabularInline):
    """Inline para mostrar capturas de observaciones"""
    model = SolicitudObservacionCaptura
    extra = 0
    fields = ('imagen', 'orden', 'fecha_creacion')
    readonly_fields = ('fecha_creacion',)
    verbose_name = "Captura"
    verbose_name_plural = "Capturas"
    can_delete = False


class SolicitudObservacionInline(admin.TabularInline):
    """Inline para mostrar y gestionar observaciones"""
    model = SolicitudObservacion
    extra = 0
    fields = (
        'tipo',
        'titulo',
        'descripcion',
        'usuario',
        'fecha_creacion',
        'resuelta',
        'fecha_resolucion'
    )
    readonly_fields = ('usuario', 'fecha_creacion', 'fecha_resolucion')
    verbose_name = "Observación"
    verbose_name_plural = "Observaciones"


@admin.register(SolicitudTesis)
class SolicitudTesisAdmin(admin.ModelAdmin):
    """Admin para gestionar solicitudes de tesis"""
    list_display = (
        'titulo_corto',
        'facultad',
        'usuario_creador',
        'estado_badge',
        'anio_emision',
        'fecha_creacion',
        'tiene_tesis_aprobada'
    )
    list_filter = (
        'estado',
        'facultad',
        'anio_emision',
        'fecha_creacion',
    )
    search_fields = (
        'titulo',
        'facultad__nombre',
        'usuario_creador__username',
        'usuario_creador__email'
    )
    readonly_fields = (
        'fecha_creacion',
        'fecha_actualizacion',
        'tiene_tesis_aprobada',
        'link_tesis_aprobada'
    )
    date_hierarchy = 'fecha_creacion'
    inlines = [SolicitudHistorialEstadoInline, SolicitudObservacionInline]

    fieldsets = (
        ('Información Básica', {
            'fields': ('titulo', 'anio_emision', 'facultad', 'usuario_creador')
        }),
        ('Estado', {
            'fields': ('estado', 'tiene_tesis_aprobada', 'link_tesis_aprobada')
        }),
        ('Archivos PDF', {
            'fields': (
                'tesis_pdf',
                'formulario_autorizacion_pdf',
                'constancia_similitud_pdf',
                'acta_conformidad_pdf',
                'dni_pdf',
                'oficio_pdf',
            )
        }),
        ('Relaciones', {
            'fields': ('tesis_aprobada',),
            'classes': ('collapse',)
        }),
        ('Fechas', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )

    def titulo_corto(self, obj):
        """Muestra el título truncado"""
        if len(obj.titulo) > 50:
            return obj.titulo[:50] + '...'
        return obj.titulo
    titulo_corto.short_description = "Título"

    def estado_badge(self, obj):
        """Muestra el estado con un badge de color"""
        colors = {
            'pendiente': '#ffc107',
            'recepcionado': '#17a2b8',
            'aprobada': '#28a745',
            'observada': '#dc3545',
        }
        color = colors.get(obj.estado, '#6c757d')
        text_color = '#fff' if obj.estado != 'pendiente' else '#000'
        return format_html(
            '<span style="background-color: {}; color: {}; '
            'padding: 4px 8px; border-radius: 4px; font-weight: 500;">{}</span>',
            color,
            text_color,
            obj.get_estado_display()
        )
    estado_badge.short_description = "Estado"

    def tiene_tesis_aprobada(self, obj):
        """Indica si tiene una tesis aprobada asociada"""
        if obj.tesis_aprobada:
            return format_html('<span style="color: green;">✓ Sí</span>')
        return format_html('<span style="color: red;">✗ No</span>')
    tiene_tesis_aprobada.short_description = "Tesis Aprobada"

    def link_tesis_aprobada(self, obj):
        """Muestra un enlace a la tesis aprobada si existe"""
        if obj.tesis_aprobada:
            url = reverse(
                'admin:gestion_tesis_tesis_change',
                args=[obj.tesis_aprobada.pk]
            )
            return format_html(
                '<a href="{}">Ver Tesis #{}</a>',
                url,
                obj.tesis_aprobada.pk
            )
        return "-"
    link_tesis_aprobada.short_description = "Enlace a Tesis"


@admin.register(SolicitudHistorialEstado)
class SolicitudHistorialEstadoAdmin(admin.ModelAdmin):
    """Admin para gestionar el historial de cambios de estado"""
    list_display = (
        'solicitud_titulo',
        'estado_anterior_display',
        'estado_nuevo_display',
        'usuario',
        'fecha_cambio'
    )
    list_filter = (
        'estado_nuevo',
        'fecha_cambio',
    )
    search_fields = (
        'solicitud__titulo',
        'usuario__username',
        'observacion'
    )
    readonly_fields = (
        'solicitud',
        'estado_anterior',
        'estado_nuevo',
        'usuario',
        'fecha_cambio',
        'observacion'
    )
    date_hierarchy = 'fecha_cambio'

    def solicitud_titulo(self, obj):
        """Muestra el título de la solicitud"""
        if len(obj.solicitud.titulo) > 50:
            return obj.solicitud.titulo[:50] + '...'
        return obj.solicitud.titulo
    solicitud_titulo.short_description = "Solicitud"

    def estado_anterior_display(self, obj):
        """Muestra el estado anterior con badge"""
        if obj.estado_anterior:
            return obj.get_estado_anterior_display()
        return "-"
    estado_anterior_display.short_description = "Estado Anterior"

    def estado_nuevo_display(self, obj):
        """Muestra el estado nuevo con badge"""
        return obj.get_estado_nuevo_display()
    estado_nuevo_display.short_description = "Estado Nuevo"

    def has_add_permission(self, request):
        """No permitir agregar manualmente, solo ver"""
        return False

    def has_change_permission(self, request, obj=None):
        """No permitir editar, solo ver"""
        return False


@admin.register(SolicitudObservacion)
class SolicitudObservacionAdmin(admin.ModelAdmin):
    """Admin para gestionar observaciones de solicitudes"""
    list_display = (
        'titulo',
        'solicitud_titulo',
        'tipo',
        'usuario',
        'resuelta_badge',
        'contar_capturas_display',
        'fecha_creacion'
    )
    list_filter = (
        'tipo',
        'resuelta',
        'fecha_creacion',
    )
    search_fields = (
        'titulo',
        'descripcion',
        'solicitud__titulo',
        'usuario__username'
    )
    readonly_fields = (
        'solicitud',
        'usuario',
        'fecha_creacion',
        'fecha_resolucion',
        'usuario_resolucion'
    )
    date_hierarchy = 'fecha_creacion'
    inlines = [SolicitudObservacionCapturaInline]

    fieldsets = (
        ('Información Básica', {
            'fields': ('solicitud', 'tipo', 'titulo', 'descripcion', 'usuario')
        }),
        ('Resolución', {
            'fields': ('resuelta', 'fecha_resolucion', 'usuario_resolucion')
        }),
        ('Fechas', {
            'fields': ('fecha_creacion',),
            'classes': ('collapse',)
        }),
    )

    def contar_capturas_display(self, obj):
        """Muestra el número de capturas"""
        count = obj.contar_capturas()
        if count > 0:
            return format_html(
                '<span style="color: #17a2b8;">{} captura(s)</span>',
                count
            )
        return "-"
    contar_capturas_display.short_description = "Capturas"

    def solicitud_titulo(self, obj):
        """Muestra el título de la solicitud"""
        if len(obj.solicitud.titulo) > 50:
            return obj.solicitud.titulo[:50] + '...'
        return obj.solicitud.titulo
    solicitud_titulo.short_description = "Solicitud"

    def resuelta_badge(self, obj):
        """Muestra si está resuelta con un badge"""
        if obj.resuelta:
            return format_html('<span style="background-color: #28a745; color: #fff; padding: 4px 8px; border-radius: 4px;">✓ Resuelta</span>')
        return format_html('<span style="background-color: #dc3545; color: #fff; '
                           'padding: 4px 8px; border-radius: 4px;">✗ Pendiente</span>')
    resuelta_badge.short_description = "Estado"


@admin.register(SolicitudObservacionCaptura)
class SolicitudObservacionCapturaAdmin(admin.ModelAdmin):
    """Admin para gestionar capturas de observaciones"""
    list_display = (
        'observacion_titulo',
        'orden',
        'imagen_thumbnail',
        'fecha_creacion'
    )
    list_filter = ('fecha_creacion',)
    search_fields = ('observacion__titulo', 'observacion__solicitud__titulo')
    readonly_fields = ('fecha_creacion',)
    date_hierarchy = 'fecha_creacion'

    def observacion_titulo(self, obj):
        """Muestra el título de la observación"""
        if len(obj.observacion.titulo) > 50:
            return obj.observacion.titulo[:50] + '...'
        return obj.observacion.titulo
    observacion_titulo.short_description = "Observación"

    def imagen_thumbnail(self, obj):
        """Muestra una miniatura de la imagen"""
        if obj.imagen:
            return format_html(
                '<img src="{}" style="max-width: 100px; max-height: 100px;" />',
                obj.imagen.url
            )
        return "-"
    imagen_thumbnail.short_description = "Vista Previa"


@admin.register(PalabraClave)
class PalabraClaveAdmin(admin.ModelAdmin):
    """Admin para gestionar palabras clave (tags)"""
    list_display = [
        'nombre',
        'slug',
        'contar_tesis_display',
        'fecha_creacion'
    ]
    list_filter = ['fecha_creacion']
    search_fields = ['nombre', 'slug', 'descripcion']
    readonly_fields = ['slug', 'fecha_creacion', 'fecha_actualizacion']
    prepopulated_fields = {'slug': ('nombre',)}

    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'slug', 'descripcion')
        }),
        ('Información del Sistema', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )

    def contar_tesis_display(self, obj):
        """Muestra el número de tesis que usan esta palabra clave"""
        count = obj.contar_tesis()
        if count > 0:
            url = reverse('admin:gestion_tesis_tesis_changelist')
            return format_html(
                '<a href="{}?palabras_clave__id__exact={}">{} tesis</a>',
                url, obj.id, count
            )
        return '0 tesis'
    contar_tesis_display.short_description = 'Tesis asociadas'

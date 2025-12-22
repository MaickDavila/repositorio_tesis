"""
Modelos para el historial y gestión de estados de solicitudes de tesis
"""
from django.db import models
from django.contrib.auth.models import User
from .solicitud_tesis import SolicitudTesis


class SolicitudHistorialEstado(models.Model):
    """
    Modelo para registrar el historial de cambios de estado de una solicitud de tesis
    """
    ESTADO_CHOICES = (
        ("pendiente", "Pendiente"),
        ("recepcionado", "Recepcionado"),
        ("aprobada", "Aprobada"),
        ("observada", "Observada"),
    )

    solicitud = models.ForeignKey(
        SolicitudTesis,
        on_delete=models.CASCADE,
        related_name='historial_estados'
    )
    estado_anterior = models.CharField(
        max_length=12,
        choices=ESTADO_CHOICES,
        null=True,
        blank=True,
        verbose_name="Estado Anterior"
    )
    estado_nuevo = models.CharField(
        max_length=12,
        choices=ESTADO_CHOICES,
        verbose_name="Estado Nuevo"
    )
    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='cambios_estado_solicitudes',
        verbose_name="Usuario que realizó el cambio"
    )
    observacion = models.TextField(
        blank=True,
        null=True,
        verbose_name="Observación o comentario"
    )
    fecha_cambio = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha del cambio"
    )

    class Meta:
        verbose_name = "Historial de Estado de Solicitud"
        verbose_name_plural = "Historial de Estados de Solicitudes"
        ordering = ['-fecha_cambio']
        indexes = [
            models.Index(fields=['solicitud', '-fecha_cambio']),
        ]

    def __str__(self):
        fecha_str = self.fecha_cambio.strftime('%d/%m/%Y %H:%M')
        estado_ant = self.estado_anterior or 'N/A'
        return (
            f"{self.solicitud.titulo} - {estado_ant} → "
            f"{self.estado_nuevo} ({fecha_str})"
        )


class SolicitudObservacion(models.Model):
    """
    Modelo para observaciones y comentarios sobre una solicitud de tesis durante la revisión
    """
    solicitud = models.ForeignKey(
        SolicitudTesis,
        on_delete=models.CASCADE,
        related_name='observaciones'
    )
    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='observaciones_solicitudes',
        verbose_name="Usuario que realiza la observación"
    )
    tipo = models.CharField(
        max_length=20,
        choices=(
            ('observacion', 'Observación'),
            ('correccion', 'Corrección'),
            ('aprobacion', 'Aprobación'),
        ),
        default='observacion',
        verbose_name="Tipo de observación"
    )
    titulo = models.CharField(
        max_length=200,
        verbose_name="Título de la observación"
    )
    descripcion = models.TextField(
        verbose_name="Descripción detallada"
    )
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de creación"
    )
    fecha_resolucion = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Fecha de resolución"
    )
    resuelta = models.BooleanField(
        default=False,
        verbose_name="¿Está resuelta?"
    )
    usuario_resolucion = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='observaciones_solicitudes_resueltas',
        verbose_name="Usuario que resolvió"
    )

    class Meta:
        verbose_name = "Observación de Solicitud"
        verbose_name_plural = "Observaciones de Solicitudes"
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['solicitud', '-fecha_creacion']),
            models.Index(fields=['solicitud', 'resuelta']),
        ]

    def __str__(self):
        estado = "Resuelta" if self.resuelta else "Pendiente"
        return f"{self.titulo} - {self.solicitud.titulo} ({estado})"

    def marcar_como_resuelta(self, usuario_resolucion=None):
        """Marca la observación como resuelta"""
        from django.utils import timezone
        self.resuelta = True
        self.fecha_resolucion = timezone.now()
        if usuario_resolucion:
            self.usuario_resolucion = usuario_resolucion
        self.save()

    def contar_capturas(self):
        """Retorna el número de capturas de pantalla asociadas"""
        return self.capturas.count()


class SolicitudObservacionCaptura(models.Model):
    """
    Modelo para almacenar capturas de pantalla asociadas a una observación
    """
    observacion = models.ForeignKey(
        SolicitudObservacion,
        on_delete=models.CASCADE,
        related_name='capturas',
        verbose_name="Observación"
    )
    imagen = models.ImageField(
        upload_to='observaciones_capturas/',
        verbose_name="Captura de Pantalla",
        help_text="Captura en formato JPG, PNG o GIF (máx. 5MB)"
    )
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de creación"
    )
    orden = models.PositiveIntegerField(
        default=0,
        verbose_name="Orden",
        help_text="Orden de visualización de la captura"
    )

    class Meta:
        verbose_name = "Captura de Observación"
        verbose_name_plural = "Capturas de Observaciones"
        ordering = ['orden', 'fecha_creacion']
        indexes = [
            models.Index(fields=['observacion', 'orden']),
        ]

    def __str__(self):
        return (
            f"Captura {self.orden + 1} - "
            f"{self.observacion.titulo}"
        )

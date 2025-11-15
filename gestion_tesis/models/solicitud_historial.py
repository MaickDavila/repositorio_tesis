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
        ("aprobada", "Aprobada"),
        ("observada", "Observada"),
        ("rechazada", "Rechazada"),
    )

    solicitud = models.ForeignKey(
        SolicitudTesis,
        on_delete=models.CASCADE,
        related_name='historial_estados'
    )
    estado_anterior = models.CharField(
        max_length=10,
        choices=ESTADO_CHOICES,
        null=True,
        blank=True,
        verbose_name="Estado Anterior"
    )
    estado_nuevo = models.CharField(
        max_length=10,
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
        return f"{self.solicitud.titulo} - {self.estado_anterior or 'N/A'} → {self.estado_nuevo} ({self.fecha_cambio.strftime('%d/%m/%Y %H:%M')})"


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
            ('rechazo', 'Rechazo'),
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

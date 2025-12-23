"""
Modelo para solicitudes de tesis (documentos subidos por facultades antes de ser aprobadas)
"""
from django.db import models
from django.contrib.auth.models import User
from .utils import tesis_file_path
from .facultad import Facultad


class SolicitudTesis(models.Model):
    """
    Modelo para solicitudes de tesis con documentos PDF subidos por facultades.
    Solo cuando se aprueba, se convierte en una Tesis real.
    """
    ESTADO_CHOICES = (
        ("pendiente", "Pendiente"),
        ("recepcionado", "Recepcionado"),
        ("aprobada", "Aprobada"),
        ("observada", "Observada"),
    )

    # Información básica
    titulo = models.CharField(
        max_length=200, verbose_name="Título de la Tesis")
    anio_emision = models.PositiveIntegerField(verbose_name="Año de Emisión")

    # Relación con facultad
    facultad = models.ForeignKey(
        Facultad,
        on_delete=models.PROTECT,
        related_name="solicitudes_tesis",
        verbose_name="Facultad"
    )

    # Usuario que creó la solicitud
    usuario_creador = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="solicitudes_creadas",
        verbose_name="Usuario que creó la solicitud"
    )

    # Archivos PDF subidos
    tesis_pdf = models.FileField(
        upload_to=tesis_file_path,
        verbose_name="PDF de la Tesis",
        help_text="Documento PDF de la tesis completa"
    )
    formulario_autorizacion_pdf = models.FileField(
        upload_to=tesis_file_path,
        verbose_name="Formulario de Autorización PDF",
        help_text="Formulario de autorización en formato PDF"
    )
    constancia_similitud_pdf = models.FileField(
        upload_to=tesis_file_path,
        verbose_name="Constancia de Similitud PDF",
        help_text="Constancia de similitud en formato PDF"
    )
    acta_conformidad_pdf = models.FileField(
        upload_to=tesis_file_path,
        verbose_name="Acta de Conformidad PDF",
        help_text="Acta de conformidad en formato PDF"
    )
    dni_pdf = models.FileField(
        upload_to=tesis_file_path,
        verbose_name="DNI PDF",
        help_text="Documento de identidad (DNI) en formato PDF",
        blank=True,
        null=True
    )
    oficio_pdf = models.FileField(
        upload_to=tesis_file_path,
        verbose_name="Oficio PDF",
        help_text="Oficio en formato PDF",
        blank=True,
        null=True
    )

    # Metadatos extraídos en formato JSON
    metadatos_json = models.JSONField(
        default=dict,
        blank=True,
        null=True,
        verbose_name="Metadatos Extraídos",
        help_text="Metadatos extraídos automáticamente de los documentos PDF en formato JSON"
    )

    # Estado y fechas
    estado = models.CharField(
        max_length=12,
        choices=ESTADO_CHOICES,
        default="pendiente",
        verbose_name="Estado"
    )
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de Creación"
    )
    fecha_actualizacion = models.DateTimeField(
        auto_now=True,
        verbose_name="Fecha de Actualización"
    )

    # Relación con Tesis (solo si fue aprobada)
    tesis_aprobada = models.OneToOneField(
        'Tesis',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="solicitud_origen",
        verbose_name="Tesis Aprobada",
        help_text="Tesis creada cuando esta solicitud fue aprobada"
    )

    class Meta:
        verbose_name = "Solicitud de Tesis"
        verbose_name_plural = "Solicitudes de Tesis"
        ordering = ["-fecha_creacion"]
        indexes = [
            models.Index(fields=['facultad', '-fecha_creacion']),
            models.Index(fields=['estado', '-fecha_creacion']),
            models.Index(fields=['usuario_creador', '-fecha_creacion']),
        ]

    def __str__(self):
        return f"{self.titulo} - {self.get_estado_display()}"

    def cambiar_estado(self, nuevo_estado, usuario=None, observacion=None):
        """
        Cambia el estado de la solicitud y registra el cambio en el historial

        Args:
            nuevo_estado: El nuevo estado ('pendiente', 'recepcionado', 'aprobada', 'observada')
            usuario: Usuario que realiza el cambio
            observacion: Observación o comentario sobre el cambio
        """
        from .solicitud_historial import SolicitudHistorialEstado

        estado_anterior = self.estado

        if nuevo_estado in dict(self.ESTADO_CHOICES).keys():
            self.estado = nuevo_estado
            self.save()

            # Registrar en el historial
            SolicitudHistorialEstado.objects.create(
                solicitud=self,
                estado_anterior=estado_anterior,
                estado_nuevo=nuevo_estado,
                usuario=usuario,
                observacion=observacion
            )

            return True
        return False

    def obtener_ultimo_cambio_estado(self):
        """Retorna el último cambio de estado registrado"""
        return self.historial_estados.first()

    def obtener_observaciones_pendientes(self):
        """Retorna las observaciones pendientes de resolución"""
        return self.observaciones.filter(resuelta=False)

    def esta_aprobada(self):
        """Verifica si la solicitud está aprobada"""
        return self.estado == 'aprobada'

    def puede_editarse(self):
        """Verifica si la solicitud puede ser editada (solo si está pendiente u observada)"""
        return self.estado in ['pendiente', 'observada']

    def puede_recepcionarse(self):
        """Verifica si la solicitud puede ser recepcionada (solo si está pendiente)"""
        return self.estado == 'pendiente'

    def contar_documentos(self):
        """
        Cuenta cuántos documentos PDF tiene la solicitud

        Returns:
            int: Número de documentos subidos
        """
        documentos = [
            self.tesis_pdf,
            self.formulario_autorizacion_pdf,
            self.constancia_similitud_pdf,
            self.acta_conformidad_pdf,
            self.dni_pdf,
            self.oficio_pdf,
        ]
        return sum(1 for doc in documentos if doc)

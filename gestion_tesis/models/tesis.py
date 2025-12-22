from django.db import models

from gestion_tesis.models.coleccion import Coleccion
from gestion_tesis.models.licencia import Licencia
from gestion_tesis.models.ocde import OCDE
from gestion_tesis.models.tipo_acceso_tesis import TipoAccesoTesis
from gestion_tesis.models.tipo_publicacion import TipoPublicacion
from .autor import Autor
from .asesor import Asesor
from .jurado import Jurado
from .disciplina import Disciplina
from .nivel import Nivel
from .tipo_tesis import TipoTesis
from .carrera import Carrera
from .facultad import Facultad
from .grado import Grado
from .escuela import Escuela
from .utils import tesis_file_path


class Tesis(models.Model):
    """Modelo principal para almacenar tesis"""

    ESTADO_CHOICES = (
        ("pendiente", "Pendiente"),
        ("aprobada", "Aprobada"),
        ("observada", "Observada"),
        ("rechazada", "Rechazada"),
    )

    titulo = models.CharField(max_length=200)
    anio_emision = models.PositiveIntegerField()
    handle = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="Handle",
        help_text="URL o identificador único del repositorio (ej: http://hdl.handle.net/123456/789)"
    )

    # Relaciones
    autores = models.ManyToManyField(Autor, related_name="tesis")
    asesores = models.ManyToManyField(Asesor, related_name="tesis_asesoradas")
    jurados = models.ManyToManyField(Jurado, related_name="tesis_evaluadas")
    disciplina = models.ForeignKey(
        Disciplina, on_delete=models.PROTECT, related_name="tesis"
    )
    nivel = models.ForeignKey(
        Nivel, on_delete=models.PROTECT, related_name="tesis")
    tipo = models.ForeignKey(
        TipoTesis, on_delete=models.PROTECT, related_name="tesis")
    facultad = models.ForeignKey(
        Facultad, on_delete=models.PROTECT, related_name="tesis"
    )
    escuela = models.ForeignKey(
        Escuela, on_delete=models.PROTECT, related_name="tesis", null=True, blank=True)
    grado = models.ForeignKey(
        Grado, on_delete=models.PROTECT, related_name="tesis")

    # Archivos
    tesis_pdf = models.FileField(upload_to=tesis_file_path)
    formulario_autorizacion_pdf = models.FileField(upload_to=tesis_file_path)
    constancia_similitud_pdf = models.FileField(upload_to=tesis_file_path)
    acta_conformidad_pdf = models.FileField(upload_to=tesis_file_path)

    # Estado y fechas
    estado = models.CharField(
        max_length=10, choices=ESTADO_CHOICES, default="pendiente"
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    # campos adicionales: TipoAccesoTesis
    tipo_acceso = models.ForeignKey(
        TipoAccesoTesis,
        on_delete=models.PROTECT,
        related_name="tesis_acceso",
        null=True,
        blank=True,
        default=1,
    )
    licencia = models.ForeignKey(
        Licencia,
        on_delete=models.PROTECT,
        related_name="tesis_licencia",
        null=True,
        blank=True,
        default=1,
    )
    tipo_publicacion = models.ForeignKey(
        TipoPublicacion,
        on_delete=models.PROTECT,
        related_name="tesis",
        null=True,
        blank=True,
    )
    ocde = models.ForeignKey(
        OCDE,
        on_delete=models.PROTECT,
        related_name="tesis",
        null=True,
        blank=True,
    )
    coleccion = models.ForeignKey(
        Coleccion,
        on_delete=models.PROTECT,
        related_name="tesis",
        null=True,
        blank=True,
    )
    palabras_clave = models.ManyToManyField(
        'PalabraClave',
        related_name="tesis",
        blank=True,
        verbose_name="Palabras Clave",
        help_text="Palabras clave o tags asociadas a esta tesis"
    )

    class Meta:
        verbose_name = "Tesis"
        verbose_name_plural = "Tesis"
        ordering = ["-fecha_creacion"]

    def __str__(self):
        return self.titulo

    def fue_exportada(self):
        """Verifica si la tesis ya ha sido exportada al menos una vez"""
        from .exportacion import TesisExportada

        return TesisExportada.objects.filter(tesis=self).exists()

    def ultima_exportacion(self):
        """Retorna la fecha de la última exportación de esta tesis"""
        from .exportacion import TesisExportada

        ultima = (
            TesisExportada.objects.filter(tesis=self)
            .order_by("-fecha_exportacion")
            .first()
        )
        return ultima.fecha_exportacion if ultima else None

    def cambiar_estado(self, nuevo_estado, usuario=None, observacion=None):
        """
        Cambia el estado de la tesis y registra el cambio en el historial

        Args:
            nuevo_estado: El nuevo estado ('pendiente', 'aprobada', 'observada', 'rechazada')
            usuario: Usuario que realiza el cambio
            observacion: Observación o comentario sobre el cambio
        """
        from .tesis_historial import TesisHistorialEstado
        from django.utils import timezone

        estado_anterior = self.estado

        if nuevo_estado in dict(self.ESTADO_CHOICES).keys():
            self.estado = nuevo_estado
            self.save()

            # Registrar en el historial
            TesisHistorialEstado.objects.create(
                tesis=self,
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

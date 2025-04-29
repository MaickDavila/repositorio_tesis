from django.db import models
from .tesis import Tesis
from django.contrib.auth.models import User


class Exportacion(models.Model):
    """Modelo para registrar exportaciones de tesis"""
    fecha_exportacion = models.DateTimeField(auto_now_add=True)
    nombre_archivo = models.CharField(max_length=255)
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='exportaciones')
    cantidad_tesis = models.PositiveIntegerField(default=0)
    
    class Meta:
        verbose_name = "Exportación"
        verbose_name_plural = "Exportaciones"
        ordering = ['-fecha_exportacion']

    def __str__(self):
        return f"Exportación {self.id} - {self.fecha_exportacion.strftime('%d/%m/%Y %H:%M')}"


class TesisExportada(models.Model):
    """Modelo para registrar qué tesis fueron exportadas en cada exportación"""
    tesis = models.ForeignKey(Tesis, on_delete=models.CASCADE, related_name='exportaciones')
    exportacion = models.ForeignKey(Exportacion, on_delete=models.CASCADE, related_name='tesis_exportadas')
    fecha_exportacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Tesis Exportada"
        verbose_name_plural = "Tesis Exportadas"
        unique_together = ['tesis', 'exportacion']
        ordering = ['-fecha_exportacion']

    def __str__(self):
        return f"{self.tesis.titulo} - {self.exportacion}" 
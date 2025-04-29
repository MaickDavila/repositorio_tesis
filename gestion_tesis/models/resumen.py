from django.db import models
from .tesis import Tesis


class Resumen(models.Model):
    """Modelo para almacenar resúmenes de tesis en diferentes idiomas"""
    tesis = models.ForeignKey(Tesis, on_delete=models.CASCADE, related_name='resumenes')
    idioma = models.CharField(max_length=50)
    contenido = models.TextField()
    
    class Meta:
        verbose_name = "Resumen"
        verbose_name_plural = "Resúmenes"
        unique_together = ['tesis', 'idioma']
        ordering = ['tesis', 'idioma']
    
    def __str__(self):
        return f"Resumen en {self.idioma} de {self.tesis.titulo}"
from django.db import models
from .facultad import Facultad


class Carrera(models.Model):
    """Modelo para representar carreras universitarias"""
    nombre = models.CharField(max_length=100)
    facultad = models.ForeignKey(
        Facultad, 
        on_delete=models.CASCADE,
        related_name='carreras',
        verbose_name="Facultad"
    )
    
    class Meta:
        verbose_name = "Carrera"
        verbose_name_plural = "Carreras"
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre
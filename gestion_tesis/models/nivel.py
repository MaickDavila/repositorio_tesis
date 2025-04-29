from django.db import models


class Nivel(models.Model):
    """Modelo para representar niveles académicos"""
    nombre = models.CharField(max_length=100)
    
    class Meta:
        verbose_name = "Nivel"
        verbose_name_plural = "Niveles"
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre
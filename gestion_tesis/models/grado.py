from django.db import models


class Grado(models.Model):
    """Modelo para representar grados académicos"""
    nombre = models.CharField(max_length=100)
    
    class Meta:
        verbose_name = "Grado"
        verbose_name_plural = "Grados"
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre
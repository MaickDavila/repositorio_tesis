from django.db import models


class Facultad(models.Model):
    """Modelo para representar facultades académicas"""
    nombre = models.CharField(max_length=100)
    
    class Meta:
        verbose_name = "Facultad"
        verbose_name_plural = "Facultades"
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre
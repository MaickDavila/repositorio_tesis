from django.db import models


class TipoTesis(models.Model):
    """Modelo para representar tipos de tesis"""
    nombre = models.CharField(max_length=100)
    
    class Meta:
        verbose_name = "Tipo de Tesis"
        verbose_name_plural = "Tipos de Tesis"
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre
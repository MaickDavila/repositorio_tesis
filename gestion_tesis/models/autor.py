from django.db import models


class Autor(models.Model):
    """Modelo para representar autores de tesis"""
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    dni = models.CharField(max_length=8, unique=True)
    correo_electronico = models.EmailField(verbose_name="Correo Electrónico", blank=True, null=True)
    
    class Meta:
        verbose_name = "Autor"
        verbose_name_plural = "Autores"
        ordering = ['apellidos', 'nombres']
    
    def __str__(self):
        return f"{self.apellidos}, {self.nombres}"
        
    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"
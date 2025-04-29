from django.db import models


class Jurado(models.Model):
    """Modelo para representar miembros del jurado de tesis"""
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    dni = models.CharField(max_length=8, unique=True, null=True, blank=True, verbose_name="DNI")
    correo_electronico = models.EmailField(verbose_name="Correo Electrónico", blank=True, null=True)
    
    class Meta:
        verbose_name = "Jurado"
        verbose_name_plural = "Jurados"
        ordering = ['apellidos', 'nombres']
    
    def __str__(self):
        return f"{self.apellidos}, {self.nombres}"
    
    def nombre_completo(self):
        return f"{self.apellidos}, {self.nombres}"
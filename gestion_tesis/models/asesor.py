from django.db import models


class Asesor(models.Model):
    """Modelo para representar asesores de tesis"""
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    dni = models.CharField(max_length=8, unique=True)
    correo_electronico = models.EmailField(verbose_name="Correo Electrónico", blank=True, null=True)
    orcid = models.CharField(max_length=19, verbose_name="ORCID", blank=True, null=True, help_text="Formato: 0000-0000-0000-0000")
    
    class Meta:
        verbose_name = "Asesor"
        verbose_name_plural = "Asesores"
        ordering = ['apellidos', 'nombres']
    
    def __str__(self):
        return f"{self.apellidos}, {self.nombres}"
        
    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"
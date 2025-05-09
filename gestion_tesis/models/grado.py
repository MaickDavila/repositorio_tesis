from django.db import models


class Grado(models.Model):
    """Modelo para representar grados académicos"""

    nombre = models.CharField(max_length=100)
    uri = models.URLField(max_length=200, null=True, blank=True)
    descripcion = models.TextField(null=True, blank=True)
    etiqueta_preferente = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        verbose_name = "Grado"
        verbose_name_plural = "Grados"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre

from django.db import models
from .facultad import Facultad


class Escuela(models.Model):
    """Modelo para representar escuelas universitarias"""

    nombre = models.CharField(max_length=100)
    facultad = models.ForeignKey(
        Facultad,
        on_delete=models.CASCADE,
        related_name="escuelas",
        verbose_name="Facultad",
    )

    class Meta:
        verbose_name = "Escuela"
        verbose_name_plural = "Escuelas"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre

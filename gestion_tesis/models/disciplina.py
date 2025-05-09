from django.db import models
from .facultad import Facultad
from .grado import Grado


class Disciplina(models.Model):
    """Modelo para representar disciplinas académicas"""

    codigo = models.CharField(max_length=20, blank=True, null=True)
    nombre = models.CharField(max_length=100)
    facultad = models.ForeignKey(
        Facultad,
        on_delete=models.CASCADE,
        related_name="disciplinas",
        verbose_name="Facultad",
    )
    grado = models.ForeignKey(
        Grado,
        on_delete=models.CASCADE,
        related_name="disciplinas",
        verbose_name="Grado Académico",
    )

    class Meta:
        verbose_name = "Disciplina"
        verbose_name_plural = "Disciplinas"
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"

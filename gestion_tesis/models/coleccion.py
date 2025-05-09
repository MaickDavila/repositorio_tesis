from django.db import models
from django.utils.translation import gettext_lazy as _

from gestion_tesis.models.nivel import Nivel
from gestion_tesis.models.tipo_tesis import TipoTesis


class Coleccion(models.Model):
    nivel = models.ForeignKey(
        Nivel,
        on_delete=models.CASCADE,
        related_name="colecciones",
        verbose_name="Nivel",
        blank=True,
        null=True,
    )
    tipo_tesis = models.ForeignKey(
        TipoTesis,
        on_delete=models.CASCADE,
        related_name="colecciones",
        verbose_name="Tipo de tesis",
        blank=True,
        null=True,
    )
    codigo_disciplina = models.CharField(
        max_length=100,
        verbose_name=_("Código de la disciplina"),
        help_text=_("Código de la disciplina"),
        blank=True,
        null=True,
    )
    descripcion = models.TextField(
        verbose_name=_("Descripción"),
        help_text=_("Descripción detallada de la colección"),
        blank=True,
    )
    uri = models.URLField(
        verbose_name=_("URI"),
        help_text=_("URI de la colección"),
        blank=True,
    )

    class Meta:
        verbose_name = _("Colección")
        verbose_name_plural = _("Colecciones")
        ordering = ["nivel", "tipo_tesis", "codigo_disciplina"]

    def __str__(self):
        return f"{self.nivel} - {self.tipo_tesis} - {self.codigo_disciplina}"

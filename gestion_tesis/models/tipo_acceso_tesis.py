from django.db import models
from django.utils.translation import gettext_lazy as _


class TipoAccesoTesis(models.Model):
    nombre = models.CharField(
        max_length=100,
        verbose_name=_("Nombre"),
        help_text=_("Nombre del tipo de acceso"),
    )

    class Meta:
        verbose_name = _("Tipo de acceso a tesis")
        verbose_name_plural = _("Tipos de acceso a tesis")
        ordering = ["nombre"]

    def __str__(self):
        return self.short_name

    @property
    def short_name(self):
        return self.nombre.split("/")[-1]

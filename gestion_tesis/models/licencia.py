from django.db import models
from django.utils.translation import gettext_lazy as _


class Licencia(models.Model):
    nombre = models.CharField(
        max_length=100, verbose_name=_("Nombre"), help_text=_("Nombre de la licencia")
    )
    url = models.URLField(
        verbose_name=_("URL"), help_text=_("URL de la licencia"), blank=True
    )

    class Meta:
        verbose_name = _("Licencia")
        verbose_name_plural = _("Licencias")
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre

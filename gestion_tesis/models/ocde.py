from django.db import models
from django.utils.translation import gettext_lazy as _


class OCDE(models.Model):
    codigo = models.CharField(
        max_length=10,
        verbose_name=_("Código"),
        help_text=_("Código de la clasificación OCDE"),
    )
    campos = models.TextField(
        verbose_name=_("Campos"),
        help_text=_("Campos de la clasificación OCDE"),
        blank=True,
        null=True,
    )
    uri = models.URLField(
        verbose_name=_("URI"),
        help_text=_("URI de la clasificación OCDE"),
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = _("Clasificación OCDE")
        verbose_name_plural = _("Clasificaciones OCDE")
        ordering = ["codigo"]

    def __str__(self):
        return f"{self.codigo} - {self.campos}"

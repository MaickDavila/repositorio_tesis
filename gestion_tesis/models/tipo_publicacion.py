from django.db import models


class TipoPublicacion(models.Model):
    """Modelo para almacenar los tipos de publicación según el estándar DRIVER 2.0"""

    tipo = models.CharField(max_length=100)
    url = models.CharField(max_length=100, unique=True)
    shown = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Tipo de Publicación"
        verbose_name_plural = "Tipos de Publicación"
        ordering = ["tipo"]

    def __str__(self):
        return self.tipo

    @staticmethod
    def get_actives():
        """Devuelve una lista de tipos de publicación activos"""
        return TipoPublicacion.objects.filter(shown=True).order_by("tipo")

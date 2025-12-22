from django.db import models
from django.utils.text import slugify


class PalabraClave(models.Model):
    """
    Modelo para palabras clave (tags) compartidas entre tesis.
    Permite buscar y reutilizar palabras clave en múltiples tesis.
    """

    nombre = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Palabra Clave",
        help_text=(
            "Nombre de la palabra clave "
            "(ej: 'Inteligencia Artificial', 'Machine Learning')"
        )
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        blank=True,
        verbose_name="Slug",
        help_text=(
            "Identificador único para la palabra clave "
            "(se genera automáticamente)"
        )
    )
    descripcion = models.TextField(
        blank=True,
        null=True,
        verbose_name="Descripción",
        help_text="Descripción opcional de la palabra clave"
    )
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de creación"
    )
    fecha_actualizacion = models.DateTimeField(
        auto_now=True,
        verbose_name="Fecha de actualización"
    )

    class Meta:
        verbose_name = "Palabra Clave"
        verbose_name_plural = "Palabras Clave"
        ordering = ['nombre']
        indexes = [
            models.Index(fields=['nombre']),
            models.Index(fields=['slug']),
        ]

    def __str__(self):
        return str(self.nombre)

    def save(self, *args, **kwargs):
        """Genera el slug automáticamente si no existe"""
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def contar_tesis(self):
        """Retorna el número de tesis que usan esta palabra clave"""
        return self.tesis.count()  # pylint: disable=no-member

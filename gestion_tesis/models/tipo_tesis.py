from django.db import models
from django.core.exceptions import ObjectDoesNotExist
from gestion_tesis.utils.text_normalizer import normalize_text


class TipoTesis(models.Model):
    """Modelo para representar tipos de tesis"""

    nombre = models.CharField(max_length=100)
    uri = models.URLField(max_length=200, null=True, blank=True)
    descripcion = models.TextField(null=True, blank=True)
    etiqueta_preferente = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        verbose_name = "Tipo de Tesis"
        verbose_name_plural = "Tipos de Tesis"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre

    @classmethod
    def get_by_name(cls, nombre):
        """Busca un tipo de tesis por su nombre"""
        try:
            # Normalizar el texto de búsqueda
            nombre_busqueda = normalize_text(nombre)

            # Obtener todos los tipos de tesis
            tipos = cls.objects.all()

            # Buscar coincidencia normalizada
            for tipo in tipos:
                if normalize_text(tipo.nombre) == nombre_busqueda:
                    return tipo

            return None
        except cls.DoesNotExist:
            return None

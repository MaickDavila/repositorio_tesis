from django.db import models
from django.core.exceptions import ObjectDoesNotExist
from gestion_tesis.utils.text_normalizer import normalize_text


class Autor(models.Model):
    """Modelo para representar autores de tesis"""

    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    dni = models.CharField(max_length=8, unique=True)
    correo_electronico = models.EmailField(
        verbose_name="Correo Electrónico", blank=True, null=True
    )

    class Meta:
        verbose_name = "Autor"
        verbose_name_plural = "Autores"
        ordering = ["apellidos", "nombres"]

    def __str__(self):
        return f"{self.apellidos}, {self.nombres}"

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"

    @classmethod
    def get_by_dni(cls, dni):
        """Busca un autor por su DNI"""
        try:
            return cls.objects.get(dni=dni)
        except ObjectDoesNotExist:
            return None

    @classmethod
    def get_by_full_name(cls, full_name):
        """Busca un autor por su nombre completo"""
        try:
            # Normalizar el texto de búsqueda
            nombre_busqueda = normalize_text(full_name)

            # Obtener todos los autores
            autores = cls.objects.all()

            # Buscar coincidencia normalizada
            for autor in autores:
                autor_nombre = f"{autor.nombres} {autor.apellidos}"
                if normalize_text(autor_nombre) == nombre_busqueda:
                    return autor

            return None
        except cls.DoesNotExist:
            return None

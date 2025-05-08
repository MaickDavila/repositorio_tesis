from django.db import models
from django.core.exceptions import ObjectDoesNotExist
from gestion_tesis.utils.text_normalizer import normalize_text


class Jurado(models.Model):
    """Modelo para representar miembros del jurado de tesis"""

    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    dni = models.CharField(max_length=8, unique=True, null=True, blank=True)
    correo_electronico = models.EmailField(unique=True, null=True, blank=True)
    especialidad = models.CharField(max_length=100)
    grado_academico = models.CharField(max_length=100)
    institucion = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Jurado"
        verbose_name_plural = "Jurados"
        ordering = ["apellidos", "nombres"]

    def __str__(self):
        return f"{self.apellidos}, {self.nombres}"

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"

    @property
    def full_name(self):
        return f"{self.apellidos}, {self.nombres}"

    @classmethod
    def get_by_dni(cls, dni):
        """Busca un jurado por su DNI"""
        try:
            return cls.objects.get(dni=dni)
        except ObjectDoesNotExist:
            return None

    @classmethod
    def get_by_full_name(cls, full_name):
        """Busca un jurado por su nombre completo"""
        try:
            # Normalizar el texto de búsqueda
            nombre_busqueda = normalize_text(full_name)

            # Obtener todos los jurados
            jurados = cls.objects.all()

            # Buscar coincidencia normalizada
            for jurado in jurados:
                jurado_nombre = f"{jurado.nombres} {jurado.apellidos}"
                if normalize_text(jurado_nombre) == nombre_busqueda:
                    return jurado

            return None
        except cls.DoesNotExist:
            return None

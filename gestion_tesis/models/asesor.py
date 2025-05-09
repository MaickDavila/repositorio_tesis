from django.db import models
from django.core.exceptions import ObjectDoesNotExist
from gestion_tesis.utils.text_normalizer import normalize_text


class Asesor(models.Model):
    """Modelo para representar asesores de tesis"""

    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    dni = models.CharField(max_length=8, blank=True, null=True)
    correo_electronico = models.EmailField(
        verbose_name="Correo Electrónico", blank=True, null=True
    )
    orcid = models.CharField(verbose_name="ORCID", max_length=19, blank=True, null=True)

    class Meta:
        verbose_name = "Asesor"
        verbose_name_plural = "Asesores"
        ordering = ["apellidos", "nombres"]

    def __str__(self):
        return f"{self.apellidos}, {self.nombres}"

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"

    @property
    def full_name(self):
        """Retorna el nombre completo en formato 'APELLIDOS, NOMBRES'"""
        return f"{self.apellidos}, {self.nombres}"

    @classmethod
    def get_by_dni(cls, dni):
        """Busca un asesor por su DNI"""
        try:
            return cls.objects.get(dni=dni)
        except ObjectDoesNotExist:
            return None

    @classmethod
    def get_by_full_name(cls, full_name):
        """Busca un asesor por su nombre completo"""
        try:
            # Normalizar el texto de búsqueda
            nombre_busqueda = normalize_text(full_name)

            # Obtener todos los asesores
            asesores = cls.objects.all()

            # Buscar coincidencia normalizada
            for asesor in asesores:
                asesor_nombre = f"{asesor.nombres} {asesor.apellidos}"
                if normalize_text(asesor_nombre) == nombre_busqueda:
                    return asesor

            return None
        except cls.DoesNotExist:
            return None

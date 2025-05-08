from django.db import models
import unicodedata
import re


class Facultad(models.Model):
    """Modelo para representar facultades académicas"""

    nombre = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Facultad"
        verbose_name_plural = "Facultades"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre

    @classmethod
    def get_by_name(cls, nombre):
        """Busca una facultad por su nombre"""
        try:
            # Normalizar el texto de búsqueda
            nombre_busqueda = cls.normalize_text(nombre)

            # Obtener todas las facultades
            facultades = cls.objects.all()

            # Buscar coincidencia normalizada
            for facultad in facultades:
                if cls.normalize_text(facultad.nombre) == nombre_busqueda:
                    return facultad

            return None
        except cls.DoesNotExist:
            return None

    @staticmethod
    def normalize_text(text):
        """Normaliza el texto para búsqueda"""
        if not text:
            return ""
        # Convertir a minúsculas
        text = text.lower()
        # Eliminar acentos
        text = (
            unicodedata.normalize("NFKD", text)
            .encode("ASCII", "ignore")
            .decode("ASCII")
        )
        # Eliminar caracteres especiales y espacios extra
        text = re.sub(r"[^a-z0-9\s]", "", text)
        # Normalizar espacios
        text = " ".join(text.split())
        return text

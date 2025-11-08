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

            # Primero buscar coincidencia exacta normalizada
            for facultad in facultades:
                if cls.normalize_text(facultad.nombre) == nombre_busqueda:
                    return facultad

            # Si no hay coincidencia exacta, buscar coincidencia parcial
            # Buscar si el nombre de la facultad está contenido en el texto buscado
            # o si el texto buscado está contenido en el nombre de la facultad
            best_match = None
            best_score = 0
            
            for facultad in facultades:
                nombre_facultad_normalizado = cls.normalize_text(facultad.nombre)
                
                # Calcular score de coincidencia
                # Si el nombre de la facultad está en el texto buscado
                if nombre_facultad_normalizado in nombre_busqueda:
                    # Score basado en la longitud del nombre de la facultad
                    score = len(nombre_facultad_normalizado) / len(nombre_busqueda) * 100
                    if score > best_score:
                        best_score = score
                        best_match = facultad
                
                # Si el texto buscado está en el nombre de la facultad (caso menos común)
                elif nombre_busqueda in nombre_facultad_normalizado:
                    score = len(nombre_busqueda) / len(nombre_facultad_normalizado) * 100
                    if score > best_score:
                        best_score = score
                        best_match = facultad
            
            # Retornar la mejor coincidencia si el score es razonable (>= 50%)
            if best_match and best_score >= 50:
                return best_match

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

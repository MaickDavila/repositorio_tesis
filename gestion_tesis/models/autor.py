from django.db import models
from gestion_tesis.utils.text_normalizer import normalize_text, normalize_text_preserve_accents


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

    @property
    def full_name(self):
        """Retorna el nombre completo en formato 'APELLIDOS, NOMBRES'"""
        return f"{self.apellidos}, {self.nombres}"

    @classmethod
    def get_by_dni(cls, dni):
        """Busca un autor por su DNI. Si hay múltiples, retorna el primero."""
        if not dni:
            return None
        # Usar filter().first() para evitar MultipleObjectsReturned
        # Retorna None si no hay resultados, o el primero si hay múltiples
        return cls.objects.filter(dni=dni).first()

    @classmethod
    def get_by_full_name(cls, full_name):
        """Busca un autor por su nombre completo usando comparación flexible de palabras"""
        if not full_name:
            return None

        try:
            # Limpiar el nombre de búsqueda
            full_name_clean = " ".join(full_name.split()).strip()

            # Obtener todos los autores
            autores = cls.objects.all()

            mejor_coincidencia = None
            mejor_puntuacion = 0

            # PRIMERA PASADA: Comparación preservando tildes
            # Normalizar preservando acentos
            nombre_busqueda_con_tildes = normalize_text_preserve_accents(
                full_name_clean)
            palabras_busqueda_con_tildes = set(
                nombre_busqueda_con_tildes.split())

            if palabras_busqueda_con_tildes:
                for autor in autores:
                    combinaciones = [
                        f"{autor.nombres} {autor.apellidos}",
                        f"{autor.apellidos} {autor.nombres}",
                        f"{autor.apellidos}, {autor.nombres}",
                        autor.nombre_completo,
                    ]

                    for combinacion in combinaciones:
                        if not combinacion:
                            continue

                        combinacion_clean = " ".join(
                            combinacion.split()).strip()

                        # Comparación exacta preservando tildes
                        if full_name_clean.lower() == combinacion_clean.lower():
                            return autor

                        # Comparación normalizada preservando tildes
                        combinacion_con_tildes = normalize_text_preserve_accents(
                            combinacion_clean)
                        palabras_combinacion_con_tildes = set(
                            combinacion_con_tildes.split())

                        palabras_coincidentes = palabras_busqueda_con_tildes.intersection(
                            palabras_combinacion_con_tildes)
                        total_palabras = len(
                            palabras_busqueda_con_tildes.union(palabras_combinacion_con_tildes))

                        if total_palabras > 0:
                            puntuacion = len(
                                palabras_coincidentes) / total_palabras

                            # Coincidencia perfecta con tildes
                            if len(palabras_coincidentes) == len(palabras_busqueda_con_tildes) and len(palabras_coincidentes) == len(palabras_combinacion_con_tildes):
                                return autor

                            if puntuacion > mejor_puntuacion:
                                mejor_puntuacion = puntuacion
                                mejor_coincidencia = autor

            # SEGUNDA PASADA: Si no se encontró con tildes, intentar sin tildes (fallback)
            if not mejor_coincidencia or mejor_puntuacion < 0.8:
                nombre_busqueda_sin_tildes = normalize_text(full_name_clean)
                palabras_busqueda_sin_tildes = set(
                    nombre_busqueda_sin_tildes.split())

                if palabras_busqueda_sin_tildes:
                    mejor_coincidencia_sin_tildes = None
                    mejor_puntuacion_sin_tildes = 0

                    for autor in autores:
                        combinaciones = [
                            f"{autor.nombres} {autor.apellidos}",
                            f"{autor.apellidos} {autor.nombres}",
                            f"{autor.apellidos}, {autor.nombres}",
                            autor.nombre_completo,
                        ]

                        for combinacion in combinaciones:
                            if not combinacion:
                                continue

                            combinacion_clean = " ".join(
                                combinacion.split()).strip()
                            combinacion_sin_tildes = normalize_text(
                                combinacion_clean)
                            palabras_combinacion_sin_tildes = set(
                                combinacion_sin_tildes.split())

                            palabras_coincidentes = palabras_busqueda_sin_tildes.intersection(
                                palabras_combinacion_sin_tildes)
                            total_palabras = len(
                                palabras_busqueda_sin_tildes.union(palabras_combinacion_sin_tildes))

                            if total_palabras > 0:
                                puntuacion = len(
                                    palabras_coincidentes) / total_palabras

                                if len(palabras_coincidentes) == len(palabras_busqueda_sin_tildes) and len(palabras_coincidentes) == len(palabras_combinacion_sin_tildes):
                                    return autor

                                if puntuacion > mejor_puntuacion_sin_tildes:
                                    mejor_puntuacion_sin_tildes = puntuacion
                                    mejor_coincidencia_sin_tildes = autor

                    # Si la coincidencia sin tildes es mejor, usarla
                    if mejor_coincidencia_sin_tildes and mejor_puntuacion_sin_tildes > mejor_puntuacion:
                        mejor_coincidencia = mejor_coincidencia_sin_tildes
                        mejor_puntuacion = mejor_puntuacion_sin_tildes

            # Retornar la mejor coincidencia si tiene al menos 80% de coincidencia
            if mejor_coincidencia and mejor_puntuacion >= 0.8:
                return mejor_coincidencia

            return None
        except Exception as e:
            # Log del error para debugging (opcional)
            import logging
            logger = logging.getLogger(__name__)
            logger.error(
                f"Error en get_by_full_name para '{full_name}': {str(e)}")
            return None

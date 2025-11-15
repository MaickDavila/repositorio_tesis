from django.db import models
from django.core.exceptions import ObjectDoesNotExist, MultipleObjectsReturned
from gestion_tesis.utils.text_normalizer import normalize_text, normalize_text_preserve_accents


class Asesor(models.Model):
    """Modelo para representar asesores de tesis"""

    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    dni = models.CharField(max_length=8, blank=True, null=True)
    correo_electronico = models.EmailField(
        verbose_name="Correo Electrónico", blank=True, null=True
    )
    orcid = models.CharField(verbose_name="ORCID",
                             max_length=19, blank=True, null=True)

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
        """Busca un asesor por su DNI. Si hay múltiples, retorna el primero."""
        if not dni:
            return None
        # Usar filter().first() para evitar MultipleObjectsReturned
        # Retorna None si no hay resultados, o el primero si hay múltiples
        return cls.objects.filter(dni=dni).first()

    @classmethod
    def get_by_full_name(cls, full_name):
        """Busca un asesor por su nombre completo usando comparación flexible de palabras"""
        if not full_name:
            return None

        try:
            # Limpiar el nombre de búsqueda
            full_name_clean = " ".join(full_name.split()).strip()

            # Obtener todos los asesores
            asesores = cls.objects.all()

            mejor_coincidencia = None
            mejor_puntuacion = 0

            # PRIMERA PASADA: Comparación preservando tildes
            nombre_busqueda_con_tildes = normalize_text_preserve_accents(
                full_name_clean)
            palabras_busqueda_con_tildes = set(
                nombre_busqueda_con_tildes.split())

            if palabras_busqueda_con_tildes:
                for asesor in asesores:
                    combinaciones = [
                        f"{asesor.nombres} {asesor.apellidos}",
                        f"{asesor.apellidos} {asesor.nombres}",
                        f"{asesor.apellidos}, {asesor.nombres}",
                        asesor.nombre_completo,
                    ]

                    for combinacion in combinaciones:
                        if not combinacion:
                            continue

                        combinacion_clean = " ".join(
                            combinacion.split()).strip()

                        if full_name_clean.lower() == combinacion_clean.lower():
                            return asesor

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

                            if len(palabras_coincidentes) == len(palabras_busqueda_con_tildes) and len(palabras_coincidentes) == len(palabras_combinacion_con_tildes):
                                return asesor

                            if puntuacion > mejor_puntuacion:
                                mejor_puntuacion = puntuacion
                                mejor_coincidencia = asesor

            # SEGUNDA PASADA: Si no se encontró con tildes, intentar sin tildes (fallback)
            if not mejor_coincidencia or mejor_puntuacion < 0.8:
                nombre_busqueda_sin_tildes = normalize_text(full_name_clean)
                palabras_busqueda_sin_tildes = set(
                    nombre_busqueda_sin_tildes.split())

                if palabras_busqueda_sin_tildes:
                    mejor_coincidencia_sin_tildes = None
                    mejor_puntuacion_sin_tildes = 0

                    for asesor in asesores:
                        combinaciones = [
                            f"{asesor.nombres} {asesor.apellidos}",
                            f"{asesor.apellidos} {asesor.nombres}",
                            f"{asesor.apellidos}, {asesor.nombres}",
                            asesor.nombre_completo,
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
                                    return asesor

                                if puntuacion > mejor_puntuacion_sin_tildes:
                                    mejor_puntuacion_sin_tildes = puntuacion
                                    mejor_coincidencia_sin_tildes = asesor

                    if mejor_coincidencia_sin_tildes and mejor_puntuacion_sin_tildes > mejor_puntuacion:
                        mejor_coincidencia = mejor_coincidencia_sin_tildes
                        mejor_puntuacion = mejor_puntuacion_sin_tildes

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

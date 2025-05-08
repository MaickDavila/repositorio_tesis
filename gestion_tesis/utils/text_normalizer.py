import unicodedata
import re


def normalize_text(text: str) -> str:
    """
    Normaliza el texto para búsqueda eliminando acentos, caracteres especiales
    y normalizando espacios.

    Args:
        text (str): Texto a normalizar

    Returns:
        str: Texto normalizado
    """
    if not text:
        return ""
    # Convertir a minúsculas
    text = text.lower()
    # Eliminar acentos
    text = unicodedata.normalize("NFKD", text).encode("ASCII", "ignore").decode("ASCII")
    # Eliminar caracteres especiales y espacios extra
    text = re.sub(r"[^a-z0-9\s]", "", text)
    # Normalizar espacios
    text = " ".join(text.split())
    return text

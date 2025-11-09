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


def normalize_text_preserve_accents(text: str) -> str:
    """
    Normaliza el texto preservando acentos y tildes, solo normaliza espacios y mayúsculas.

    Args:
        text (str): Texto a normalizar

    Returns:
        str: Texto normalizado preservando acentos
    """
    if not text:
        return ""
    # Convertir a minúsculas (preserva tildes)
    text = text.lower()
    # Normalizar espacios múltiples
    text = " ".join(text.split())
    # Eliminar solo caracteres especiales que no sean letras con acentos
    text = re.sub(r"[^\w\s]", "", text, flags=re.UNICODE)
    return text.strip()

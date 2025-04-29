import uuid
import os

def tesis_file_path(instance, filename):
    """Genera la ruta de archivo para las tesis"""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('tesis_documentos', filename)
#!/usr/bin/env python
"""
Script para crear un superusuario si no existe
"""

import os
import sys
import django
from django.contrib.auth import get_user_model

# Añadir directorio raíz del proyecto al path de Python
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Configurar entorno de Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "repositorio_tesis.settings")
django.setup()

User = get_user_model()


def create_superuser_if_not_exists(email, password, username=None):
    """Crear un superusuario si no existe"""

    if not username:
        # Si no se proporciona un nombre de usuario, usa la parte del email antes de @
        username = email.split("@")[0]

    print(f"Verificando si existe el superusuario con email: {email}")

    # Buscar un usuario con el email proporcionado
    user_exists = User.objects.filter(email=email).exists()

    if user_exists:
        print(f"Ya existe un usuario con el email {email}.")
        return

    try:
        # Crear un nuevo superusuario
        User.objects.create_superuser(username=username, email=email, password=password)
        print(f"Superusuario {username} ({email}) creado con éxito.")
    except Exception as e:
        print(f"Error al crear el superusuario: {e}")


if __name__ == "__main__":
    # Email y contraseña predeterminados
    DEFAULT_ADMIN_EMAIL = "maick@davila.com"
    DEFAULT_ADMIN_PASSWORD = "djmaickxd"

    # Usar valores del entorno si están disponibles
    admin_email = os.environ.get("DJANGO_ADMIN_EMAIL", DEFAULT_ADMIN_EMAIL)
    admin_password = os.environ.get("DJANGO_ADMIN_PASSWORD", DEFAULT_ADMIN_PASSWORD)
    admin_username = os.environ.get("DJANGO_ADMIN_USERNAME", None)

    create_superuser_if_not_exists(admin_email, admin_password, admin_username)

#!/usr/bin/env python
"""
Script para actualizar la contraseña de un superusuario existente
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


def update_superuser_password(email, password):
    """Actualizar la contraseña de un superusuario existente"""

    print(f"Buscando usuario con email: {email}")

    try:
        # Buscar un usuario con el email proporcionado
        user = User.objects.get(email=email)
        user.set_password(password)
        user.save()
        print(
            f"Contraseña del usuario {user.username} ({email}) actualizada con éxito."
        )
    except User.DoesNotExist:
        print(f"No se encontró un usuario con el email {email}.")
    except Exception as e:
        print(f"Error al actualizar la contraseña: {e}")


if __name__ == "__main__":
    # Email y contraseña predeterminados
    DEFAULT_ADMIN_EMAIL = "maick@davila.com"
    DEFAULT_ADMIN_PASSWORD = "djmaickxd"

    # Usar valores del entorno si están disponibles
    admin_email = os.environ.get("DJANGO_ADMIN_EMAIL", DEFAULT_ADMIN_EMAIL)
    admin_password = os.environ.get("DJANGO_ADMIN_PASSWORD", DEFAULT_ADMIN_PASSWORD)

    update_superuser_password(admin_email, admin_password)

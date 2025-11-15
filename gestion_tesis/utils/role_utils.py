"""
Utilidades para verificar roles de usuario
"""
from django.contrib.auth.models import Group
from gestion_tesis.models import PerfilUsuario


def user_has_role(user, role_name):
    """
    Verifica si un usuario tiene un rol específico.

    Args:
        user: Usuario de Django
        role_name: Nombre del rol (grupo) a verificar

    Returns:
        bool: True si el usuario tiene el rol, False en caso contrario
    """
    if not user or not user.is_authenticated:
        return False

    return user.groups.filter(name=role_name).exists()


def is_admin(user):
    """
    Verifica si el usuario es administrador.

    Args:
        user: Usuario de Django

    Returns:
        bool: True si el usuario es admin, False en caso contrario
    """
    return user_has_role(user, 'admin') or (user.is_authenticated and user.is_superuser)


def is_facultad(user):
    """
    Verifica si el usuario pertenece al rol de facultad.

    Args:
        user: Usuario de Django

    Returns:
        bool: True si el usuario es de facultad, False en caso contrario
    """
    return user_has_role(user, 'facultad')


def get_user_role(user):
    """
    Obtiene el rol principal del usuario.

    Args:
        user: Usuario de Django

    Returns:
        str: 'admin', 'facultad' o None
    """
    if not user or not user.is_authenticated:
        return None

    if is_admin(user):
        return 'admin'
    elif is_facultad(user):
        return 'facultad'

    return None


def get_user_facultad(user):
    """
    Obtiene la facultad del usuario si tiene perfil y facultad asignada.

    Args:
        user: Usuario de Django

    Returns:
        Facultad o None
    """
    if not user or not user.is_authenticated:
        return None
    
    return PerfilUsuario.obtener_facultad_usuario(user)

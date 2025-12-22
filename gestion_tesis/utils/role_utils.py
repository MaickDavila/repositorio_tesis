"""
Utilidades para verificar roles de usuario
"""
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
    return (user_has_role(user, 'admin') or
            (user.is_authenticated and user.is_superuser))


def is_recepcion(user):
    """
    Verifica si el usuario pertenece al rol de recepción.

    Args:
        user: Usuario de Django

    Returns:
        bool: True si el usuario es de recepción, False en caso contrario
    """
    return user_has_role(user, 'recepcion')


def is_digitador(user):
    """
    Verifica si el usuario pertenece al rol de digitador.

    Args:
        user: Usuario de Django

    Returns:
        bool: True si el usuario es digitador, False en caso contrario
    """
    return user_has_role(user, 'digitador')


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
    Prioridad: admin > recepcion > digitador > facultad

    Args:
        user: Usuario de Django

    Returns:
        str: 'admin', 'recepcion', 'digitador', 'facultad' o None
    """
    if not user or not user.is_authenticated:
        return None

    # Verificar en orden de prioridad
    if is_admin(user):
        return 'admin'
    elif is_recepcion(user):
        return 'recepcion'
    elif is_digitador(user):
        return 'digitador'
    elif is_facultad(user):
        return 'facultad'

    return None


def has_permission(user, permission_name):
    """
    Verifica si un usuario tiene un permiso específico.
    Los permisos se basan en roles.

    Args:
        user: Usuario de Django
        permission_name: Nombre del permiso a verificar

    Returns:
        bool: True si el usuario tiene el permiso, False en caso contrario
    """
    if not user or not user.is_authenticated:
        return False

    # Los administradores tienen todos los permisos
    if is_admin(user):
        return True

    # Definir permisos por rol
    permissions = {
        'admin': [
            'view_tesis', 'add_tesis', 'change_tesis', 'delete_tesis',
            'view_autor', 'add_autor', 'change_autor', 'delete_autor',
            'view_asesor', 'add_asesor', 'change_asesor', 'delete_asesor',
            'view_jurado', 'add_jurado', 'change_jurado', 'delete_jurado',
            'view_facultad', 'add_facultad', 'change_facultad',
            'delete_facultad', 'view_carrera', 'add_carrera',
            'change_carrera', 'delete_carrera', 'view_disciplina',
            'add_disciplina', 'change_disciplina', 'delete_disciplina',
            'view_solicitud', 'change_solicitud', 'delete_solicitud',
            'view_usuario', 'add_usuario', 'change_usuario',
            'delete_usuario', 'export_tesis', 'change_tesis_estado',
        ],
        'recepcion': [
            'view_tesis', 'add_tesis', 'change_tesis',
            'view_autor', 'add_autor', 'change_autor',
            'view_asesor', 'add_asesor', 'change_asesor',
            'view_jurado', 'add_jurado', 'change_jurado',
            'view_facultad', 'view_carrera', 'view_disciplina',
            'view_solicitud', 'change_solicitud',
        ],
        'digitador': [
            'view_tesis', 'add_tesis', 'change_tesis',
            'view_autor', 'add_autor', 'change_autor',
            'view_asesor', 'add_asesor', 'change_asesor',
            'view_jurado', 'add_jurado', 'change_jurado',
            'view_facultad', 'view_carrera', 'view_disciplina',
        ],
        'facultad': [
            'view_tesis', 'view_solicitud', 'add_solicitud',
            'change_solicitud', 'view_autor', 'view_asesor',
        ],
    }

    role = get_user_role(user)
    if not role:
        return False

    return permission_name in permissions.get(role, [])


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

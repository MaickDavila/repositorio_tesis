"""
Template tags para verificar roles de usuario
"""
from django import template
from gestion_tesis.utils import role_utils

register = template.Library()


@register.filter
def is_admin(user):
    """Verifica si el usuario es administrador"""
    return role_utils.is_admin(user)


@register.filter
def is_recepcion(user):
    """Verifica si el usuario pertenece al rol de recepción"""
    return role_utils.is_recepcion(user)


@register.filter
def is_digitador(user):
    """Verifica si el usuario pertenece al rol de digitador"""
    return role_utils.is_digitador(user)


@register.filter
def is_facultad(user):
    """Verifica si el usuario pertenece al rol de facultad"""
    return role_utils.is_facultad(user)


@register.filter
def get_user_role(user):
    """Obtiene el rol del usuario"""
    return role_utils.get_user_role(user)


@register.filter
def has_permission(user, permission_name):
    """Verifica si el usuario tiene un permiso específico"""
    return role_utils.has_permission(
        user, permission_name
    )


@register.filter
def user_display_name(user):
    """Obtiene el nombre completo del usuario o el username si no tiene nombre"""
    if not user or not user.is_authenticated:
        return ""

    if user.get_full_name():
        return user.get_full_name()
    return user.username


@register.filter
def user_facultad(user):
    """Obtiene la facultad del usuario"""
    facultad = role_utils.get_user_facultad(user)
    if facultad:
        return facultad.nombre
    return None

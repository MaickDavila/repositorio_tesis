"""
Template tags para mostrar badges de estado de solicitudes y tesis
"""
from django import template
from django.utils.safestring import mark_safe

register = template.Library()

# Configuración estandarizada de estados
ESTADO_CONFIG = {
    'pendiente': {
        'label': 'Pendiente',
        'icon': 'fa-clock',
        'bg_color': '#ffc107',
        'text_color': '#000',
        'class': 'estado-pendiente'
    },
    'recepcionado': {
        'label': 'Recepcionado',
        'icon': 'fa-inbox',
        'bg_color': '#17a2b8',
        'text_color': '#fff',
        'class': 'estado-recepcionado'
    },
    'aprobada': {
        'label': 'Aprobada',
        'icon': 'fa-check-circle',
        'bg_color': '#28a745',
        'text_color': '#fff',
        'class': 'estado-aprobada'
    },
    'observada': {
        'label': 'Observada',
        'icon': 'fa-exclamation-triangle',
        'bg_color': '#dc3545',
        'text_color': '#fff',
        'class': 'estado-observada'
    },
}


@register.simple_tag
def estado_badge(estado, show_icon=True):
    """
    Genera un badge HTML para el estado de una solicitud o tesis

    Args:
        estado: El estado de la solicitud/tesis (pendiente, recepcionado, aprobada, observada)
        show_icon: Si se muestra el icono (default: True)

    Returns:
        HTML del badge con el estado
    """
    if estado not in ESTADO_CONFIG:
        return f'<span class="badge bg-secondary">{estado}</span>'

    config = ESTADO_CONFIG[estado]
    icon_html = f'<i class="fas {config["icon"]} me-1"></i>' if show_icon else ''

    html = (
        f'<span class="badge estado-badge {config["class"]}">'
        f'{icon_html}{config["label"]}'
        f'</span>'
    )
    return mark_safe(html)


@register.simple_tag
def estado_config(estado):
    """
    Retorna la configuración de un estado

    Args:
        estado: El estado de la solicitud/tesis

    Returns:
        Diccionario con la configuración del estado
    """
    return ESTADO_CONFIG.get(estado, {})


@register.filter
def estado_color(estado):
    """
    Retorna el color de fondo de un estado

    Args:
        estado: El estado de la solicitud/tesis

    Returns:
        Color hexadecimal
    """
    config = ESTADO_CONFIG.get(estado, {})
    return config.get('bg_color', '#6c757d')


@register.filter
def estado_icon(estado):
    """
    Retorna el icono de un estado

    Args:
        estado: El estado de la solicitud/tesis

    Returns:
        Clase del icono Font Awesome
    """
    config = ESTADO_CONFIG.get(estado, {})
    return config.get('icon', 'fa-circle')

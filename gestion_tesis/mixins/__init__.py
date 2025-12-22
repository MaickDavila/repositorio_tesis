"""Mixins para la aplicación de gestión de tesis"""

from .breadcrumb_mixin import BreadcrumbMixin
from .base_mixin import BaseMixin
from .permission_mixins import (
    AdminRequiredMixin,
    RecepcionRequiredMixin,
    DigitadorRequiredMixin,
    FacultadRequiredMixin,
    PermissionRequiredMixin
)

__all__ = [
    'BreadcrumbMixin',
    'BaseMixin',
    'AdminRequiredMixin',
    'RecepcionRequiredMixin',
    'DigitadorRequiredMixin',
    'FacultadRequiredMixin',
    'PermissionRequiredMixin'
]

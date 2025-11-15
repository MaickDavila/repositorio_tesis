"""
Modelo para el perfil extendido de usuario
"""
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from .facultad import Facultad


class PerfilUsuario(models.Model):
    """
    Perfil extendido de usuario que almacena información adicional,
    como la facultad a la que pertenece (para usuarios con rol 'facultad')
    """
    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='perfil',
        verbose_name="Usuario"
    )
    facultad = models.ForeignKey(
        Facultad,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='usuarios',
        verbose_name="Facultad",
        help_text="Facultad a la que pertenece el usuario (solo para usuarios con rol 'facultad')"
    )

    class Meta:
        verbose_name = "Perfil de Usuario"
        verbose_name_plural = "Perfiles de Usuario"
        ordering = ['usuario__username']

    def __str__(self):
        if self.facultad:
            return f"{self.usuario.username} - {self.facultad.nombre}"
        return f"{self.usuario.username}"

    @property
    def tiene_facultad(self):
        """Verifica si el usuario tiene una facultad asignada"""
        return self.facultad is not None

    @classmethod
    def obtener_facultad_usuario(cls, usuario):
        """
        Obtiene la facultad de un usuario si tiene perfil y facultad asignada
        
        Args:
            usuario: Instancia de User
            
        Returns:
            Facultad o None
        """
        try:
            perfil = cls.objects.get(usuario=usuario)
            return perfil.facultad
        except cls.DoesNotExist:
            return None


@receiver(post_save, sender=User)
def crear_perfil_usuario(sender, instance, created, **kwargs):
    """
    Señal que crea automáticamente un perfil cuando se crea un usuario
    """
    if created:
        PerfilUsuario.objects.get_or_create(usuario=instance)


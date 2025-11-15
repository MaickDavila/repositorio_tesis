"""
Señales para el modelo Tesis
"""
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.contrib.auth.models import AnonymousUser
from gestion_tesis.models import Tesis, TesisHistorialEstado


@receiver(pre_save, sender=Tesis)
def registrar_cambio_estado(sender, instance, **kwargs):
    """
    Registra el cambio de estado en el historial cuando se modifica el estado
    """
    if instance.pk:  # Solo si es una actualización, no una creación
        try:
            tesis_anterior = Tesis.objects.get(pk=instance.pk)
            if tesis_anterior.estado != instance.estado:
                # El cambio se registrará en post_save para tener acceso al usuario
                instance._estado_cambiado = True
                instance._estado_anterior = tesis_anterior.estado
        except Tesis.DoesNotExist:
            pass


@receiver(post_save, sender=Tesis)
def guardar_cambio_estado_historial(sender, instance, created, **kwargs):
    """
    Guarda el cambio de estado en el historial después de guardar
    """
    if not created and hasattr(instance, '_estado_cambiado') and instance._estado_cambiado:
        # Intentar obtener el usuario del request si está disponible
        usuario = getattr(instance, '_usuario_cambio', None)
        
        TesisHistorialEstado.objects.create(
            tesis=instance,
            estado_anterior=getattr(instance, '_estado_anterior', None),
            estado_nuevo=instance.estado,
            usuario=usuario,
            observacion=getattr(instance, '_observacion_cambio', None)
        )
        
        # Limpiar atributos temporales
        if hasattr(instance, '_estado_cambiado'):
            delattr(instance, '_estado_cambiado')
        if hasattr(instance, '_estado_anterior'):
            delattr(instance, '_estado_anterior')
        if hasattr(instance, '_usuario_cambio'):
            delattr(instance, '_usuario_cambio')
        if hasattr(instance, '_observacion_cambio'):
            delattr(instance, '_observacion_cambio')


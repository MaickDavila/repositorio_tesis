from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from gestion_tesis.models.solicitud_tesis import SolicitudTesis


@receiver(pre_save, sender=SolicitudTesis)
def track_status_change(sender, instance, **kwargs):
    """
    Almacena el estado anterior de la solicitud antes de guardarla
    para detectar cambios en post_save.
    """
    if instance.pk:
        try:
            old_instance = SolicitudTesis.objects.get(pk=instance.pk)
            instance._old_estado = old_instance.estado
        except SolicitudTesis.DoesNotExist:
            instance._old_estado = None
    else:
        instance._old_estado = None


@receiver(post_save, sender=SolicitudTesis)
def notify_status_change_faculty(sender, instance, created, **kwargs):
    """
    Notifica a la facultad cuando el administrador cambia el estado
    de su solicitud de tesis.
    """
    if not created and hasattr(instance, '_old_estado'):
        old_estado = instance._old_estado
        nuevo_estado = instance.estado

        # Notificar solo si el estado realmente cambió
        # y si no fue la propia facultad quien lo cambió (mediante _is_correction)
        if old_estado != nuevo_estado and not getattr(instance, '_is_correction', False):
            channel_layer = get_channel_layer()
            user_group = f"user_{instance.usuario_creador.id}" if instance.usuario_creador else None

            if user_group:
                notification_data = {
                    "type": "status_change",
                    "id": instance.id,
                    "titulo": instance.titulo,
                    "old_estado": old_estado,
                    "nuevo_estado": nuevo_estado,
                    "nuevo_estado_display": instance.get_estado_display(),
                    "fecha": instance.fecha_actualizacion.strftime("%Y-%m-%d %H:%M:%S")
                }

                async_to_sync(channel_layer.group_send)(
                    user_group,
                    {
                        "type": "send_notification",
                        "data": notification_data
                    }
                )


@receiver(post_save, sender=SolicitudTesis)
def notify_new_solicitud(sender, instance, created, **kwargs):
    """
    Notifica a los administradores cuando se crea una nueva solicitud
    o cuando una solicitud observada es corregida y enviada de nuevo.
    """
    is_correction = getattr(instance, '_is_correction', False)
    if created or is_correction:
        channel_layer = get_channel_layer()

        # Seleccionar la fecha adecuada para la notificación
        if created:
            fecha_notif = instance.fecha_creacion.strftime("%Y-%m-%d %H:%M:%S")
        else:
            fecha_notif = instance.fecha_actualizacion.strftime(
                "%Y-%m-%d %H:%M:%S")

        notification_data = {
            "type": "new_solicitud",
            "is_correction": is_correction,
            "id": instance.id,
            "titulo": instance.titulo,
            "facultad": instance.facultad.nombre,
            "usuario": instance.usuario_creador.username if instance.usuario_creador else "Desconocido",
            "fecha": fecha_notif
        }

        # Enviar a los administradores y recepción vía WebSocket
        # El grupo "admins" incluye tanto administradores como recepción
        async_to_sync(channel_layer.group_send)(
            "admins",
            {
                "type": "send_notification",
                "data": notification_data
            }
        )

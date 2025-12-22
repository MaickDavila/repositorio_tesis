import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async


class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]

        if self.user.is_authenticated:
            # Todos los usuarios autenticados se unen a su propio grupo
            self.user_group_name = f"user_{self.user.id}"
            await self.channel_layer.group_add(
                self.user_group_name,
                self.channel_name
            )

            # Si el usuario es admin o recepción, también se une al grupo de administradores
            from .utils.role_utils import is_admin, is_recepcion
            is_admin_user = await database_sync_to_async(is_admin)(self.user)
            is_recepcion_user = await database_sync_to_async(is_recepcion)(self.user)

            if is_admin_user or is_recepcion_user:
                await self.channel_layer.group_add(
                    "admins",
                    self.channel_name
                )

            await self.accept()
        else:
            await self.close()

    async def disconnect(self, close_code):
        if self.user.is_authenticated:
            await self.channel_layer.group_discard(
                self.user_group_name,
                self.channel_name
            )

            from .utils.role_utils import is_admin, is_recepcion
            is_admin_user = await database_sync_to_async(is_admin)(self.user)
            is_recepcion_user = await database_sync_to_async(is_recepcion)(self.user)

            if is_admin_user or is_recepcion_user:
                await self.channel_layer.group_discard(
                    "admins",
                    self.channel_name
                )

    async def send_notification(self, event):
        # Enviar notificación al cliente
        await self.send(text_data=json.dumps(event["data"]))

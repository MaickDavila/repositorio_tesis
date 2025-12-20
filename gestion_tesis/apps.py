from django.apps import AppConfig


class GestionTesisConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gestion_tesis'

    def ready(self):
        """Importa las señales cuando la aplicación está lista"""
        import gestion_tesis.signals.tesis_signals  # noqa
        import gestion_tesis.signals.notification_signals  # noqa

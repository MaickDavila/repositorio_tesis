import json
import os
from django.core.management.base import BaseCommand
from django.conf import settings
from gestion_tesis.models.tipo_publicacion import TipoPublicacion


class Command(BaseCommand):
    help = "Carga los tipos de publicación desde el archivo JSON"

    def handle(self, *args, **options):
        # Ruta al archivo JSON
        json_path = os.path.join(
            settings.BASE_DIR, "gestion_tesis", "data", "tipo_publicacion.json"
        )

        try:
            with open(json_path, "r", encoding="utf-8") as file:
                tipos_publicacion = json.load(file)
        except FileNotFoundError:
            self.stdout.write(
                self.style.ERROR(f"No se encontró el archivo {json_path}")
            )
            return
        except json.JSONDecodeError:
            self.stdout.write(
                self.style.ERROR(f"El archivo {json_path} no contiene un JSON válido")
            )
            return

        self.stdout.write("Iniciando carga de tipos de publicación...")

        # Contador para estadísticas
        creados = 0
        actualizados = 0

        for item in tipos_publicacion:
            tipo_publicacion, created = TipoPublicacion.objects.update_or_create(
                url=item["url"], defaults={"tipo": item["tipo"]}
            )

            if created:
                creados += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Tipo de publicación creado: {item["tipo"]}')
                )
            else:
                actualizados += 1
                self.stdout.write(
                    self.style.WARNING(
                        f'Tipo de publicación actualizado: {item["tipo"]}'
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"\nProceso completado. Creados: {creados}, Actualizados: {actualizados}"
            )
        )

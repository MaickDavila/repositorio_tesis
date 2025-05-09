from django.core.management.base import BaseCommand
from django.db import transaction
import json
import os
from gestion_tesis.models import Licencia


class Command(BaseCommand):
    help = "Carga los datos iniciales de licencia"

    def handle(self, *args, **options):
        json_path = os.path.join("gestion_tesis", "data", "licencia.json")

        try:
            if not os.path.exists(json_path):
                self.stdout.write(
                    self.style.ERROR(f"✗ Archivo no encontrado: licencia.json")
                )
                return

            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            with transaction.atomic():
                # Eliminar datos existentes
                Licencia.objects.all().delete()
                self.stdout.write(self.style.SUCCESS("✓ Datos existentes eliminados"))

                # Crear nuevos registros
                for item in data:
                    Licencia.objects.create(
                        id=item["id"], nombre=item["nombre"], url=item.get("url")
                    )

            self.stdout.write(
                self.style.SUCCESS(f"✓ {len(data)} registros de licencia creados")
            )

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"✗ Error: {str(e)}"))

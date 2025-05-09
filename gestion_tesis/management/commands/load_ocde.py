from django.core.management.base import BaseCommand
from django.db import transaction
import json
import os
from gestion_tesis.models import OCDE


class Command(BaseCommand):
    help = "Carga los datos iniciales de OCDE"

    def handle(self, *args, **options):
        json_path = os.path.join("gestion_tesis", "data", "ocde.json")

        try:
            if not os.path.exists(json_path):
                self.stdout.write(
                    self.style.ERROR(f"✗ Archivo no encontrado: ocde.json")
                )
                return

            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            with transaction.atomic():
                # Eliminar datos existentes
                OCDE.objects.all().delete()
                self.stdout.write(self.style.SUCCESS("✓ Datos existentes eliminados"))

                # Crear nuevos registros
                for item in data:
                    if item["codigo"] == "":
                        continue

                    OCDE.objects.create(
                        id=item["id"],
                        codigo=item["codigo"],
                        campos=item.get("campos"),
                        uri=item.get("uri"),
                    )

            self.stdout.write(
                self.style.SUCCESS(f"✓ {len(data)} registros de OCDE creados")
            )

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"✗ Error: {str(e)}"))

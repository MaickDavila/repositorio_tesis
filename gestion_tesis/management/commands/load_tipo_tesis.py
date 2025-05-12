from django.core.management.base import BaseCommand
from django.db import transaction
import json
import os
from gestion_tesis.models import TipoTesis


class Command(BaseCommand):
    help = "Carga los datos iniciales de tipo de tesis"

    def handle(self, *args, **options):
        json_path = os.path.join("gestion_tesis", "data", "tipo_tesis.json")

        try:
            if not os.path.exists(json_path):
                self.stdout.write(
                    self.style.ERROR(f"✗ Archivo no encontrado: tipo_tesis.json")
                )
                return

            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            with transaction.atomic():
                # Eliminar datos existentes
                TipoTesis.objects.all().delete()
                self.stdout.write(self.style.SUCCESS("✓ Datos existentes eliminados"))

                # Crear nuevos registros
                for item in data:
                    TipoTesis.objects.create(
                        id=item["id"],
                        nombre=item["nombre"],
                        uri=item["uri"],
                        descripcion=item["descripcion"],
                        etiqueta_preferente=item["etiqueta_preferente"],
                    )

            self.stdout.write(
                self.style.SUCCESS(f"✓ {len(data)} registros de tipo de tesis creados")
            )

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"✗ Error: {str(e)}"))

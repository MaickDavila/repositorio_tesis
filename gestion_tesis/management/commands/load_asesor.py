from django.core.management.base import BaseCommand
from django.db import transaction
import json
import os
from gestion_tesis.models import Asesor


class Command(BaseCommand):
    help = "Carga los datos iniciales de asesor"

    def handle(self, *args, **options):
        json_path = os.path.join("gestion_tesis", "data", "asesor.json")

        try:
            if not os.path.exists(json_path):
                self.stdout.write(
                    self.style.ERROR(f"✗ Archivo no encontrado: asesor.json")
                )
                return

            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            with transaction.atomic():
                # Eliminar datos existentes
                Asesor.objects.all().delete()
                self.stdout.write(self.style.SUCCESS("✓ Datos existentes eliminados"))

                # Crear nuevos registros
                for item in data:
                    # Separar nombres_y_apellidos
                    nombres_y_apellidos = item["nombres_y_apellidos"].split(",")
                    apellidos = nombres_y_apellidos[0].strip()
                    nombres = (
                        nombres_y_apellidos[1].strip()
                        if len(nombres_y_apellidos) > 1
                        else ""
                    )

                    Asesor.objects.create(
                        nombres=nombres,
                        apellidos=apellidos,
                        orcid=item.get("orcid"),
                        dni=item.get("dni"),
                    )

            self.stdout.write(
                self.style.SUCCESS(f"✓ {len(data)} registros de asesor creados")
            )

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"✗ Error: {str(e)}"))

from django.core.management.base import BaseCommand
from django.db import transaction
import json
import os
from gestion_tesis.models import Disciplina, Grado, Facultad


class Command(BaseCommand):
    help = "Carga los datos iniciales de disciplina"

    def handle(self, *args, **options):
        json_path = os.path.join("gestion_tesis", "data", "disciplina.json")

        try:
            if not os.path.exists(json_path):
                self.stdout.write(
                    self.style.ERROR(f"✗ Archivo no encontrado: disciplina.json")
                )
                return

            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            with transaction.atomic():
                # Eliminar datos existentes
                Disciplina.objects.all().delete()
                self.stdout.write(self.style.SUCCESS("✓ Datos existentes eliminados"))

                # Crear nuevos registros
                for item in data:
                    try:
                        grado = (
                            Grado.objects.get(id=item["grado_id"])
                            if item.get("grado_id")
                            else None
                        )
                        facultad = (
                            Facultad.objects.get(id=item["facultad_id"])
                            if item.get("facultad_id")
                            else None
                        )

                        Disciplina.objects.create(
                            id=item["id"],
                            codigo=item["codigo"],
                            nombre=item["nombre"],
                            grado=grado,
                            facultad=facultad,
                        )
                    except (Grado.DoesNotExist, Facultad.DoesNotExist) as e:
                        self.stdout.write(
                            self.style.WARNING(
                                f"⚠ No se encontró la relación para disciplina {item['id']}: {str(e)}"
                            )
                        )
                        # Crear disciplina sin relaciones
                        Disciplina.objects.create(
                            id=item["id"], codigo=item["codigo"], nombre=item["nombre"]
                        )

            self.stdout.write(
                self.style.SUCCESS(f"✓ {len(data)} registros de disciplina creados")
            )

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"✗ Error: {str(e)}"))

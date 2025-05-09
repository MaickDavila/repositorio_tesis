from django.core.management.base import BaseCommand
from django.db import transaction
import json
import os
from gestion_tesis.models import Coleccion, Nivel, TipoTesis, Disciplina


class Command(BaseCommand):
    help = "Carga los datos iniciales de colección"

    def handle(self, *args, **options):
        json_path = os.path.join("gestion_tesis", "data", "coleccion.json")

        try:
            if not os.path.exists(json_path):
                self.stdout.write(
                    self.style.ERROR(f"✗ Archivo no encontrado: coleccion.json")
                )
                return

            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            with transaction.atomic():
                # Eliminar datos existentes
                Coleccion.objects.all().delete()
                self.stdout.write(self.style.SUCCESS("✓ Datos existentes eliminados"))

                # Crear nuevos registros
                for item in data:
                    try:
                        nivel = (
                            Nivel.objects.get(id=item["nivel_id"])
                            if item.get("nivel_id")
                            else None
                        )
                        tipo_tesis = (
                            TipoTesis.objects.get(id=item["tipo_tesis_id"])
                            if item.get("tipo_tesis_id")
                            else None
                        )
                        disciplina = (
                            Disciplina.objects.get(codigo=item["codigo_disciplina"])
                            if item.get("codigo_disciplina")
                            else None
                        )

                        Coleccion.objects.create(
                            id=item["id"],
                            nivel=nivel,
                            tipo_tesis=tipo_tesis,
                            codigo_disciplina=disciplina,
                            descripcion=item.get("descripcion"),
                            uri=item.get("uri"),
                        )
                    except (
                        Nivel.DoesNotExist,
                        TipoTesis.DoesNotExist,
                        Disciplina.DoesNotExist,
                    ) as e:
                        self.stdout.write(
                            self.style.WARNING(
                                f"⚠ No se encontró la relación para colección {item['id']}: {str(e)}"
                            )
                        )
                        # Crear colección sin relaciones
                        Coleccion.objects.create(
                            id=item["id"],
                            descripcion=item.get("descripcion"),
                            uri=item.get("uri"),
                        )

            self.stdout.write(
                self.style.SUCCESS(f"✓ {len(data)} registros de colección creados")
            )

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"✗ Error: {str(e)}"))

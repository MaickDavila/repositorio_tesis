from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = "Carga todos los datos iniciales en el orden correcto"

    def handle(self, *args, **options):
        # Lista de comandos en orden de ejecución
        commands = [
            "load_nivel",
            "load_grado",
            "load_facultad",
            "load_tipo_tesis",
            "load_tipo_acceso_tesis",
            "load_licencia",
            "load_ocde",
            "load_disciplina",
            "load_asesor",
            "load_coleccion",
            "load_tipo_publicacion",
        ]

        for command in commands:
            try:
                self.stdout.write(f"Ejecutando {command}...")
                call_command(command)
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"✗ Error en {command}: {str(e)}"))
                return

        self.stdout.write(
            self.style.SUCCESS("¡Proceso de carga de datos iniciales completado!")
        )

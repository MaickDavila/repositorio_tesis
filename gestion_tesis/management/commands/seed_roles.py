from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group
from django.db import transaction


class Command(BaseCommand):
    help = "Crea los roles iniciales del sistema (admin, recepcion, digitador, facultad)"

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Elimina los roles existentes antes de crearlos',
        )

    def handle(self, *args, **options):
        roles_data = [
            {
                'name': 'admin',
                'description': 'Administrador del sistema con acceso completo'
            },
            {
                'name': 'recepcion',
                'description': 'Usuario de recepción con permisos para recibir y revisar tesis'
            },
            {
                'name': 'digitador',
                'description': 'Usuario digitador con permisos para ingresar y editar metadatos'
            },
            {
                'name': 'facultad',
                'description': 'Usuario de facultad con permisos limitados a su facultad'
            }
        ]

        try:
            with transaction.atomic():
                if options['reset']:
                    # Eliminar roles existentes si se especifica --reset
                    Group.objects.filter(
                        name__in=[role['name'] for role in roles_data]).delete()
                    self.stdout.write(
                        self.style.WARNING("✓ Roles existentes eliminados")
                    )

                created_count = 0
                updated_count = 0

                for role_data in roles_data:
                    group, created = Group.objects.get_or_create(
                        name=role_data['name']
                    )

                    if created:
                        created_count += 1
                        self.stdout.write(
                            self.style.SUCCESS(
                                f"✓ Rol '{role_data['name']}' creado exitosamente"
                            )
                        )
                    else:
                        updated_count += 1
                        self.stdout.write(
                            self.style.WARNING(
                                f"→ Rol '{role_data['name']}' ya existe, se mantiene"
                            )
                        )

                # Resumen
                self.stdout.write("")
                self.stdout.write(
                    self.style.SUCCESS(
                        f"✓ Proceso completado: {created_count} rol(es) creado(s), "
                        f"{updated_count} rol(es) existente(s)"
                    )
                )

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"✗ Error al crear roles: {str(e)}")
            )
            raise

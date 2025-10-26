from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import IntegrityError


class Command(BaseCommand):
    help = "Crea el superusuario inicial si no existe"

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            default='maick',
            help='Nombre de usuario del superusuario (default: maick)',
        )
        parser.add_argument(
            '--email',
            default='maick@example.com',
            help='Email del superusuario (default: maick@example.com)',
        )
        parser.add_argument(
            '--password',
            default='djmaickxd',
            help='Contraseña del superusuario (default: djmaickxd)',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Forzar la creación incluso si el usuario ya existe',
        )

    def handle(self, *args, **options):
        User = get_user_model()
        username = options['username']
        email = options['email']
        password = options['password']
        force = options['force']

        # Verificar si el usuario ya existe
        if User.objects.filter(username=username).exists():
            if not force:
                self.stdout.write(
                    self.style.WARNING(
                        f"⚠️  El usuario '{username}' ya existe. Usa --force para recrearlo.")
                )
                return
            else:
                # Eliminar usuario existente
                User.objects.filter(username=username).delete()
                self.stdout.write(
                    f"🗑️  Usuario '{username}' existente eliminado.")

        try:
            # Crear el superusuario
            user = User.objects.create_superuser(
                username=username,
                email=email,
                password=password
            )

            self.stdout.write(
                self.style.SUCCESS(
                    f"✅ Superusuario '{username}' creado exitosamente!")
            )
            self.stdout.write(f"   📧 Email: {email}")
            self.stdout.write(f"   🔑 Usuario: {username}")

        except IntegrityError as e:
            self.stdout.write(
                self.style.ERROR(f"❌ Error de integridad: {str(e)}")
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"❌ Error creando superusuario: {str(e)}")
            )

from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.db import connection
import sys


class Command(BaseCommand):
    help = "Comando de despliegue para Railway: ejecuta migraciones y carga datos iniciales"

    def add_arguments(self, parser):
        parser.add_argument(
            '--skip-migrations',
            action='store_true',
            help='Saltar la ejecución de migraciones',
        )
        parser.add_argument(
            '--skip-data',
            action='store_true',
            help='Saltar la carga de datos iniciales',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Forzar la ejecución incluso si hay errores',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS("🚀 Iniciando proceso de despliegue...")
        )

        # Verificar conexión a la base de datos
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            self.stdout.write("✅ Conexión a la base de datos exitosa")
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(
                    f"❌ Error de conexión a la base de datos: {str(e)}")
            )
            if not options['force']:
                sys.exit(1)

        # Ejecutar migraciones
        if not options['skip_migrations']:
            self.stdout.write("📦 Ejecutando migraciones...")
            try:
                # Primero verificar el estado de las migraciones
                call_command('showmigrations', verbosity=1)

                # Ejecutar migraciones
                call_command('migrate', verbosity=2, interactive=False)

                # Verificar que no hay migraciones pendientes
                self.stdout.write("🔍 Verificando migraciones pendientes...")
                call_command('showmigrations', verbosity=1)

                self.stdout.write("✅ Migraciones completadas exitosamente")
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"❌ Error en migraciones: {str(e)}")
                )
                if not options['force']:
                    sys.exit(1)
        else:
            self.stdout.write("⏭️  Saltando migraciones...")

        # Cargar datos iniciales
        if not options['skip_data']:
            self.stdout.write("📊 Cargando datos iniciales...")
            try:
                call_command('load_initial_data')
                self.stdout.write("✅ Datos iniciales cargados exitosamente")
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(
                        f"❌ Error cargando datos iniciales: {str(e)}")
                )
                if not options['force']:
                    sys.exit(1)
        else:
            self.stdout.write("⏭️  Saltando carga de datos iniciales...")

        # Crear superusuario inicial
        self.stdout.write("👤 Creando superusuario inicial...")
        try:
            call_command('create_initial_superuser',
                         username='maick',
                         email='maick@example.com',
                         password='djmaickxd')
            self.stdout.write("✅ Superusuario inicial creado exitosamente")
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"❌ Error creando superusuario: {str(e)}")
            )
            if not options['force']:
                sys.exit(1)

        # Verificar que las tablas existen
        self.stdout.write("🔍 Verificando tablas creadas...")
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name LIKE '%gestion_tesis%'
                    ORDER BY table_name;
                """)
                tables = cursor.fetchall()
                if tables:
                    self.stdout.write(
                        f"✅ Se encontraron {len(tables)} tablas:")
                    for table in tables:
                        self.stdout.write(f"   - {table[0]}")
                else:
                    self.stdout.write(
                        "⚠️  No se encontraron tablas de la aplicación")
        except Exception as e:
            self.stdout.write(
                self.style.WARNING(
                    f"⚠️  No se pudo verificar las tablas: {str(e)}")
            )

        self.stdout.write(
            self.style.SUCCESS(
                "🎉 ¡Proceso de despliegue completado exitosamente!")
        )

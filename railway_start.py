#!/usr/bin/env python
"""
Script de inicio para Railway que maneja migraciones y configuración
"""
import os
import sys
import subprocess
import django
from django.core.management import execute_from_command_line


def run_command(command, description):
    """Ejecuta un comando y maneja errores"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True,
                                check=True, capture_output=True, text=True)
        print(f"✅ {description} completado")
        return True
    except subprocess.CalledProcessError as e:
        print(f"⚠️ Error en {description}: {e}")
        print(f"Output: {e.stdout}")
        print(f"Error: {e.stderr}")
        return False


def main():
    print("🚀 Iniciando configuración para Railway...")

    # Configurar Django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE',
                          'repositorio_tesis.settings')
    django.setup()

    # Ejecutar migraciones
    run_command("python manage.py migrate --noinput",
                "Migraciones de base de datos")

    # Recopilar archivos estáticos
    run_command("python manage.py collectstatic --noinput",
                "Recopilación de archivos estáticos")

    print("✅ Configuración completada")

    # Iniciar Gunicorn
    print("🚀 Iniciando servidor Gunicorn...")
    port = os.getenv('PORT', '8000')
    subprocess.run([
        'gunicorn',
        'repositorio_tesis.wsgi:application',
        '--bind', f'0.0.0.0:{port}',
        '--workers', '2',
        '--timeout', '120'
    ])


if __name__ == '__main__':
    main()

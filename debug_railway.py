#!/usr/bin/env python
"""
Script de diagnóstico para Railway
"""
import os
import sys
import django


def check_environment():
    """Verifica la configuración del entorno"""
    print("🔍 Diagnóstico de Railway")
    print("=" * 40)

    # Variables de entorno
    print(f"PORT: {os.getenv('PORT', 'No definido')}")
    print(f"DEBUG: {os.getenv('DEBUG', 'No definido')}")
    print(
        f"SECRET_KEY: {'Definido' if os.getenv('SECRET_KEY') else 'No definido'}")
    print(
        f"DATABASE_URL: {'Definido' if os.getenv('DATABASE_URL') else 'No definido'}")

    # Configurar Django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE',
                          'repositorio_tesis.settings')

    try:
        django.setup()
        print("✅ Django configurado correctamente")
    except Exception as e:
        print(f"❌ Error configurando Django: {e}")
        return False

    # Verificar configuración
    try:
        from django.conf import settings
        print(f"✅ DEBUG: {settings.DEBUG}")
        print(f"✅ ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}")
        print(f"✅ DATABASES: {settings.DATABASES['default']['ENGINE']}")
    except Exception as e:
        print(f"❌ Error en configuración: {e}")
        return False

    # Verificar base de datos
    try:
        from django.db import connection
        connection.ensure_connection()
        print("✅ Conexión a base de datos exitosa")
    except Exception as e:
        print(f"❌ Error de base de datos: {e}")
        return False

    print("✅ Diagnóstico completado - Todo parece estar bien")
    return True


if __name__ == '__main__':
    if check_environment():
        print("🚀 Iniciando servidor...")
        import subprocess
        port = os.getenv('PORT', '8000')
        subprocess.run([
            'gunicorn',
            'repositorio_tesis.wsgi:application',
            '--bind', f'0.0.0.0:{port}',
            '--workers', '1',
            '--timeout', '300'
        ])
    else:
        print("❌ Hay problemas de configuración")
        sys.exit(1)

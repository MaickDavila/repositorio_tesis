#!/usr/bin/env python
"""
Script para optimizar PostgreSQL
Este script ejecuta comandos VACUUM y ANALYZE para optimizar el rendimiento de PostgreSQL.
"""

import os
import sys
import django
from django.db import connection

# Añadir directorio raíz del proyecto al path de Python
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Configurar entorno de Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "repositorio_tesis.settings")
django.setup()


def optimize_postgres():
    """Ejecutar VACUUM ANALYZE para optimizar PostgreSQL"""
    print("Optimizando PostgreSQL...")

    # Verificar si estamos usando PostgreSQL
    if "postgresql" not in connection.vendor:
        print("Este script solo funciona con PostgreSQL.")
        return

    try:
        with connection.cursor() as cursor:
            # Ejecuta VACUUM ANALYZE para optimizar todas las tablas
            cursor.execute("VACUUM ANALYZE;")
            print("VACUUM ANALYZE completado exitosamente.")

            # Ejecuta REINDEX para reconstruir índices
            cursor.execute("REINDEX DATABASE current_database();")
            print("REINDEX completado exitosamente.")

            # Obtener estadísticas de la base de datos
            cursor.execute(
                """
                SELECT relname, n_live_tup, n_dead_tup,
                CASE WHEN n_live_tup > 0 THEN
                    n_dead_tup::float / n_live_tup::float * 100
                ELSE 0 END AS dead_percentage
                FROM pg_stat_user_tables
                ORDER BY n_dead_tup DESC;
            """
            )

            print("\nEstadísticas de tablas:")
            print("Tabla\t\tFilas Vivas\tFilas Muertas\t% Muerto")
            for row in cursor.fetchall():
                print(f"{row[0][:15]}\t{row[1]}\t\t{row[2]}\t\t{row[3]:.2f}%")

    except Exception as e:
        print(f"Error optimizando PostgreSQL: {e}")


if __name__ == "__main__":
    optimize_postgres()

#!/bin/bash

# Navegar al directorio raíz del proyecto
cd "$(dirname "$0")/.." || exit

# Definir puerto predeterminado con posibilidad de sobrescribirlo
PG_PORT=${POSTGRES_PORT:-5432}

# Asegurarse de que las variables de entorno estén configuradas
export $(grep -v '^#' .env | xargs) 2>/dev/null || true

# Crear una copia de seguridad de los datos actuales
echo "Creando copia de seguridad de los datos..."
python manage.py dumpdata --exclude auth.permission --exclude contenttypes > data_backup.json

# Configurar la base de datos PostgreSQL temporalmente
echo "Configurando conexión a PostgreSQL en puerto $PG_PORT..."
export DATABASE_URL=postgresql://postgres:postgres@localhost:$PG_PORT/repositorio_tesis

# Ejecutar migraciones en PostgreSQL
echo "Ejecutando migraciones en PostgreSQL..."
python manage.py migrate

# Cargar los datos desde la copia de seguridad
echo "Cargando datos en PostgreSQL..."
python manage.py loaddata data_backup.json

echo "Migración completada. Ahora puedes ejecutar tu aplicación con Docker Compose."
echo "Recuerda modificar el .env para usar PostgreSQL permanentemente." 
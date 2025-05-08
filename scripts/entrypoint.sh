#!/bin/bash

# Esperar a que PostgreSQL esté disponible
echo "Esperando a que PostgreSQL esté disponible..."
while ! pg_isready -h db -p 5432 -U postgres; do
  sleep 1
done
echo "PostgreSQL está disponible"

# Ejecutar migraciones
echo "Aplicando migraciones..."
python manage.py migrate --no-input

# Crear superusuario si no existe
echo "Verificando superusuario..."
python scripts/create_superuser.py

# Ejecutar el comando proporcionado (normalmente gunicorn)
exec "$@" 
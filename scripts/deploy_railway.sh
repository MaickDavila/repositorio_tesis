#!/bin/bash

# Script de despliegue para Railway
# Este script ejecuta migraciones y carga datos iniciales

set -e  # Salir si cualquier comando falla

echo "🚀 Iniciando proceso de despliegue en Railway..."

# Verificar que estamos en el directorio correcto
if [ ! -f "manage.py" ]; then
    echo "❌ Error: manage.py no encontrado. Asegúrate de estar en el directorio raíz del proyecto."
    exit 1
fi

# Ejecutar migraciones
echo "📦 Ejecutando migraciones..."
python manage.py migrate --noinput

# Verificar que las migraciones se ejecutaron correctamente
if [ $? -eq 0 ]; then
    echo "✅ Migraciones completadas exitosamente"
else
    echo "❌ Error en las migraciones"
    exit 1
fi

# Cargar datos iniciales
echo "📊 Cargando datos iniciales..."
python manage.py load_initial_data

# Verificar que los datos se cargaron correctamente
if [ $? -eq 0 ]; then
    echo "✅ Datos iniciales cargados exitosamente"
else
    echo "❌ Error cargando datos iniciales"
    exit 1
fi

# Verificar el estado de la base de datos
echo "🔍 Verificando estado de la base de datos..."
python manage.py showmigrations

echo "🎉 ¡Proceso de despliegue completado exitosamente!"

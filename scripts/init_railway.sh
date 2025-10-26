#!/bin/bash

# Script de inicialización para Railway
# Este script asegura que la base de datos esté configurada correctamente

set -e  # Salir si cualquier comando falla

echo "🚀 Iniciando configuración de base de datos en Railway..."

# Verificar que estamos en el directorio correcto
if [ ! -f "manage.py" ]; then
    echo "❌ Error: manage.py no encontrado. Asegúrate de estar en el directorio raíz del proyecto."
    exit 1
fi

# Verificar conexión a la base de datos
echo "🔍 Verificando conexión a la base de datos..."
python manage.py dbshell --command="SELECT 1;" || {
    echo "❌ Error: No se puede conectar a la base de datos"
    exit 1
}

# Ejecutar migraciones
echo "📦 Ejecutando migraciones..."
python manage.py migrate --noinput --verbosity=2

# Verificar que las migraciones se aplicaron
echo "✅ Verificando migraciones aplicadas..."
python manage.py showmigrations --plan | grep -E "\[ \]" && {
    echo "⚠️  Advertencia: Hay migraciones pendientes"
    python manage.py migrate --noinput --verbosity=2
}

# Cargar datos iniciales
echo "📊 Cargando datos iniciales..."
python manage.py load_initial_data

# Crear superusuario inicial
echo "👤 Creando superusuario inicial..."
python manage.py create_initial_superuser

# Verificar que las tablas existen
echo "🔍 Verificando tablas creadas..."
python manage.py dbshell --command="SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_name LIKE '%auth%';"

echo "🎉 ¡Configuración de base de datos completada exitosamente!"

#!/bin/bash

# Script de inicio para Railway
# Este script se ejecuta automáticamente cuando Railway despliega la aplicación

echo "🚀 Iniciando aplicación en Railway..."

# Ejecutar migraciones
echo "📊 Ejecutando migraciones de base de datos..."
python manage.py migrate --noinput

# Recopilar archivos estáticos
echo "📁 Recopilando archivos estáticos..."
python manage.py collectstatic --noinput

# Crear superusuario si no existe (solo en el primer despliegue)
echo "👤 Verificando superusuario..."
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Superusuario creado: admin/admin123')
else:
    print('Superusuario ya existe')
"

# Cargar datos iniciales si no existen
echo "📚 Cargando datos iniciales..."
python manage.py shell -c "
from gestion_tesis.models import Facultad
if not Facultad.objects.exists():
    exec(open('data_load.py').read())
    print('Datos iniciales cargados')
else:
    print('Datos iniciales ya existen')
"

echo "✅ Aplicación lista para usar!"

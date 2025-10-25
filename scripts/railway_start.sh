#!/bin/bash

# Script de inicio simplificado para Railway
echo "🚀 Iniciando aplicación en Railway..."

# Ejecutar migraciones (solo si es necesario)
echo "📊 Ejecutando migraciones..."
python manage.py migrate --noinput || echo "⚠️ Error en migraciones, continuando..."

# Recopilar archivos estáticos
echo "📁 Recopilando archivos estáticos..."
python manage.py collectstatic --noinput || echo "⚠️ Error en archivos estáticos, continuando..."

echo "✅ Configuración básica completada"

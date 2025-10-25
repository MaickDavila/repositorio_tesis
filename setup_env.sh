#!/bin/bash

# Script para configurar el entorno de desarrollo o producción

echo "🔧 Configurador de entorno para Repositorio de Tesis"
echo "=================================================="
echo ""

# Verificar si ya existe un archivo .env
if [ -f ".env" ]; then
    echo "⚠️  Ya existe un archivo .env"
    read -p "¿Deseas sobrescribirlo? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "❌ Operación cancelada"
        exit 1
    fi
fi

echo "Selecciona el entorno:"
echo "1) Desarrollo local"
echo "2) Producción (Railway)"
echo ""

read -p "Ingresa tu opción (1 o 2): " -n 1 -r
echo

case $REPLY in
    1)
        echo "📁 Configurando entorno de desarrollo..."
        cp development.env .env
        echo "✅ Archivo .env configurado para desarrollo"
        echo "🚀 Puedes ejecutar: python manage.py runserver"
        ;;
    2)
        echo "📁 Configurando entorno de producción..."
        cp production.env .env
        echo "✅ Archivo .env configurado para producción"
        echo "🚀 Listo para desplegar en Railway"
        ;;
    *)
        echo "❌ Opción inválida"
        exit 1
        ;;
esac

echo ""
echo "📋 Variables configuradas:"
echo "=========================="
cat .env | grep -v "^#" | grep -v "^$"
echo ""
echo "🎉 ¡Configuración completada!"

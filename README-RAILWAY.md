# Despliegue en Railway

Este documento explica cómo desplegar el Repositorio de Tesis Universitarias en Railway usando Docker.

## Requisitos previos

1. Tener una cuenta en [Railway](https://railway.app/)
2. Tener instalado Git en tu computadora
3. (Opcional) CLI de Railway instalado

## Pasos para el despliegue

### 1. Preparar el proyecto

Asegúrate de que tu proyecto tiene los siguientes archivos configurados correctamente:

- `Dockerfile`
- `.dockerignore`
- `requirements.txt` (con todas las dependencias)
- Configuración en `settings.py` para usar variables de entorno

### 2. Subir el proyecto a Git

Railway puede desplegar directamente desde un repositorio Git:

```bash
git add .
git commit -m "Preparar proyecto para Railway"
git push origin main
```

### 3. Crear un nuevo proyecto en Railway

1. Inicia sesión en [Railway](https://railway.app/)
2. Haz clic en "New Project"
3. Selecciona "Deploy from GitHub repo"
4. Conecta tu repositorio de GitHub
5. Selecciona el repositorio que contiene tu proyecto

### 4. Configurar variables de entorno

En Railway, ve a la sección "Variables" y configura las siguientes variables:

- `DEBUG`: False
- `SECRET_KEY`: Una clave secreta segura (genera una nueva para producción)
- `ALLOWED_HOSTS`: .railway.app,tu-dominio-personalizado.com (opcional, ya configurado por defecto)

### 5. Agregar una base de datos PostgreSQL (opcional)

1. En tu proyecto de Railway, haz clic en "New"
2. Selecciona "Database" > "PostgreSQL"
3. Railway automáticamente proporcionará la variable `DATABASE_URL` a tu aplicación

### 6. Configurar el dominio (opcional)

1. Ve a la sección "Settings" de tu proyecto
2. En "Domains", puedes configurar un dominio personalizado o usar el proporcionado por Railway

## Comandos útiles

Si tienes la CLI de Railway instalada, puedes usar estos comandos:

```bash
# Iniciar sesión
railway login

# Iniciar un nuevo proyecto
railway init

# Vincular proyecto existente
railway link

# Desplegar proyecto
railway up

# Ver logs
railway logs

# Ejecutar comandos en el entorno de Railway
railway run python manage.py migrate
railway run python manage.py createsuperuser
```

## Configuración automática

El proyecto ahora incluye configuración automática que se ejecuta en cada despliegue:

- ✅ **Migraciones automáticas**: Se ejecutan automáticamente al desplegar
- ✅ **Archivos estáticos**: Se recopilan automáticamente
- ✅ **Superusuario**: Se crea automáticamente (admin/admin123)
- ✅ **Datos iniciales**: Se cargan automáticamente si no existen

### Configuración manual (si es necesario)

Si necesitas ejecutar comandos manualmente:

1. Ve a la sección "Settings" > "Services" > "Generate Command"
2. Ejecuta las migraciones: `python manage.py migrate`
3. Carga datos iniciales: `python manage.py shell -c "exec(open('data_load.py').read())"`
4. Crear superusuario: `python manage.py createsuperuser`

## Problemas comunes

- **Error 503**: Verifica los logs para ver si Gunicorn está funcionando correctamente
- **Archivos estáticos no se cargan**: Comprueba la configuración de Whitenoise en `settings.py`
- **Error de conexión a la base de datos**: Verifica la variable `DATABASE_URL` en Railway

## Recursos adicionales

- [Documentación oficial de Railway](https://docs.railway.app/)
- [Guía de Django en Railway](https://docs.railway.app/guides/django)
- [Documentación de Django](https://docs.djangoproject.com/)

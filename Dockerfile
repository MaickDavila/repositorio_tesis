FROM python:3.12-slim

# Instalar Node.js, npm y dependencias necesarias para PostgreSQL
RUN apt-get update && apt-get install -y \
    nodejs \
    npm \
    postgresql-client \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Establecer variables de entorno
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBUG=False
ENV HOT_RELOAD=False

# Variables para el superusuario predeterminado
ENV DJANGO_ADMIN_EMAIL=maick@davila.com
ENV DJANGO_ADMIN_PASSWORD=djmaickxd
ENV DJANGO_ADMIN_USERNAME=maick

# Establecer directorio de trabajo
WORKDIR /app

# Instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar proyecto
COPY . .

# Recolectar archivos estáticos
RUN python manage.py collectstatic --noinput

# Exponer puerto
EXPOSE 8000

# Script de inicio para esperar que la base de datos esté lista antes de iniciar la aplicación
COPY ./scripts/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Comando para ejecutar la aplicación
ENTRYPOINT ["/entrypoint.sh"]
CMD ["gunicorn", "--config", "config/gunicorn_config.py", "repositorio_tesis.wsgi:application"] 
# Archivos de Configuración

Este directorio contiene archivos de configuración para diferentes componentes del sistema.

## Configuraciones disponibles

### gunicorn_config.py

Configuración optimizada para Gunicorn, el servidor WSGI utilizado en producción.

Características principales:
- Número de workers calculado automáticamente en función de los núcleos de CPU
- Tiempo de espera de solicitudes aumentado a 90 segundos
- Configuración de hilos y conexiones para un rendimiento óptimo
- Configuración de seguridad para limitar el tamaño de solicitudes

Uso:
```bash
# Se utiliza automáticamente a través de Docker
gunicorn --config config/gunicorn_config.py repositorio_tesis.wsgi:application

# Para uso manual
gunicorn --config config/gunicorn_config.py --bind 0.0.0.0:8000 repositorio_tesis.wsgi:application
``` 
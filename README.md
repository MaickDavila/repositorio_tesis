# Repositorio de Tesis

Este proyecto Django está configurado para gestionar un repositorio de tesis académicas.

## Configuración del entorno

1. Clona este repositorio
2. Activa el entorno virtual:
   ```
   source venv/bin/activate  # En Linux/Mac
   venv\Scripts\activate     # En Windows
   ```
3. Instala las dependencias:
   ```
   pip install -r requirements.txt
   ```
4. Ejecuta las migraciones:
   ```
   python manage.py migrate
   ```
5. Inicia el servidor de desarrollo:
   ```
   python manage.py runserver
   ```

## Estructura del proyecto

- `repositorio_tesis/` - Módulo principal del proyecto Django
- `static/` - Archivos estáticos (CSS, JavaScript, imágenes)
- `media/` - Archivos subidos por los usuarios
- `templates/` - Plantillas HTML
- `venv/` - Entorno virtual de Python

## Agregar nuevas aplicaciones

Para crear una nueva aplicación modular, usa el siguiente comando:

```
python manage.py startapp nombre_app
```

Luego, agrega la aplicación a la lista `LOCAL_APPS` en `settings.py`.
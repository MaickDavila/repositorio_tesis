# Repositorio de Tesis

Sistema web para la gestión y consulta de tesis académicas desarrollado con Django.

## Descripción

El Repositorio de Tesis es una aplicación web que permite catalogar, buscar y visualizar tesis académicas. Facilita a las instituciones educativas la organización de sus documentos académicos y proporciona a los estudiantes e investigadores un acceso sencillo a trabajos anteriores.

## Funcionalidades

- Registro y gestión de tesis
- Catalogación por facultad, carrera, y grado académico
- Registro de autores, asesores y jurados
- Gestión de documentos PDF asociados a las tesis
- Búsqueda avanzada de tesis por diversos criterios
- Panel de administración para usuarios autorizados

## Requisitos

- Python 3.9+
- Django 5.0+
- Otras dependencias listadas en `requirements.txt`

## Instalación

1. Clona este repositorio:
   ```
   git clone https://github.com/MaickDavila/repositorio_tesis.git
   cd repositorio_tesis
   ```

2. Crea y activa un entorno virtual:
   ```
   python -m venv venv
   
   # En Linux/Mac
   source venv/bin/activate
   
   # En Windows
   venv\Scripts\activate
   ```

3. Instala las dependencias:
   ```
   pip install -r requirements.txt
   ```

4. Crea un archivo `.env` en la raíz del proyecto con las siguientes variables:
   ```
   SECRET_KEY=tu_clave_secreta
   DEBUG=True
   ```

5. Ejecuta las migraciones para crear la base de datos:
   ```
   python manage.py migrate
   ```

6. Crea un superusuario para administrar el sistema:
   ```
   python manage.py createsuperuser
   ```

7. Inicia el servidor de desarrollo:
   ```
   python manage.py runserver
   ```

8. Accede a la aplicación en [http://127.0.0.1:8000/](http://127.0.0.1:8000/) y al panel de administración en [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

## Estructura del proyecto

- `repositorio_tesis/` - Configuración principal del proyecto Django
- `gestion_tesis/` - Aplicación principal con modelos y vistas
- `static/` - Archivos estáticos (CSS, JavaScript, imágenes)
- `media/` - Archivos PDF de tesis y documentos asociados
- `templates/` - Plantillas HTML organizadas por secciones

## Desarrollo

Para contribuir al proyecto:

1. Crea una rama para tu funcionalidad: `git checkout -b nueva-funcionalidad`
2. Realiza tus cambios y haz commits: `git commit -m "Agregar nueva funcionalidad"`
3. Sube tus cambios: `git push origin nueva-funcionalidad`
4. Crea un Pull Request

## Licencia

Este proyecto está licenciado bajo [MIT License](LICENSE).
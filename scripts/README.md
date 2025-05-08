# Scripts de Utilidad

Este directorio contiene scripts para mantenimiento y operaciones del sistema.

## Scripts disponibles

### entrypoint.sh

Script de inicio para contenedores Docker. Espera a que la base de datos PostgreSQL esté disponible antes de iniciar la aplicación.

Uso (a través de Docker):
```
# Se ejecuta automáticamente a través de ENTRYPOINT en el Dockerfile
```

### migrate_to_postgres.sh

Script para migrar datos desde SQLite a PostgreSQL.

Uso:
```bash
# Con el puerto PostgreSQL predeterminado (5432)
./scripts/migrate_to_postgres.sh

# Con un puerto PostgreSQL personalizado
POSTGRES_PORT=5433 ./scripts/migrate_to_postgres.sh
```

### optimize_postgres.py

Script para optimizar el rendimiento de la base de datos PostgreSQL.

Uso:
```bash
python scripts/optimize_postgres.py
```

Operaciones realizadas:
- VACUUM ANALYZE: Limpia filas muertas y actualiza estadísticas
- REINDEX: Reconstruye índices para optimizar consultas
- Muestra estadísticas de tablas para identificar problemas

### create_superuser.py

Script para crear un superusuario predeterminado si no existe.

Uso:
```bash
python scripts/create_superuser.py
```

Configuración:
- El script verifica si existe un usuario con el email especificado
- Si no existe, crea un superusuario con las credenciales predeterminadas
- Las credenciales se pueden configurar mediante variables de entorno:
  - DJANGO_ADMIN_EMAIL: Email del superusuario (default: maick@davila.com)
  - DJANGO_ADMIN_PASSWORD: Contraseña del superusuario (default: djmaickxd)
  - DJANGO_ADMIN_USERNAME: Nombre de usuario (default: maick)

### update_superuser.py

Script para actualizar la contraseña de un superusuario existente.

Uso:
```bash
python scripts/update_superuser.py
```

Configuración:
- El script busca un usuario con el email especificado
- Si existe, actualiza su contraseña
- Las credenciales se pueden configurar mediante variables de entorno:
  - DJANGO_ADMIN_EMAIL: Email del superusuario (default: maick@davila.com)
  - DJANGO_ADMIN_PASSWORD: Contraseña a establecer (default: djmaickxd) 
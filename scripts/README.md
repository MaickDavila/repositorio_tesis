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

### train_faculty_regex.py

Script interactivo para entrenar y mejorar los patrones regex de extracción de facultad desde PDFs de tesis.

Este script permite:
- Probar diferentes patrones regex en PDFs de tesis reales
- Ver los resultados de extracción y compararlos con las facultades existentes
- Probar múltiples patrones sugeridos automáticamente
- Guardar ejemplos exitosos y fallidos para análisis posterior
- Ver el contexto del texto donde se encuentran las coincidencias

Uso:
```bash
# Procesar todos los PDFs de scripts/tesis/ en batch (RECOMENDADO)
python scripts/train_faculty_regex.py --batch

# Probar patrones personalizados en batch
python scripts/train_faculty_regex.py --batch --patterns "PATRÓN1" "PATRÓN2"

# Modo interactivo (solicita ruta del PDF)
python scripts/train_faculty_regex.py --interactive

# Probar con un PDF específico
python scripts/train_faculty_regex.py ruta/al/tesis.pdf

# Analizar resultados guardados anteriormente
python scripts/train_faculty_regex.py --analyze

# Probar múltiples patrones sugeridos
python scripts/train_faculty_regex.py ruta/al/tesis.pdf --test-patterns
```

Funcionalidades:
1. **Procesamiento en batch**: Procesa automáticamente todos los PDFs de `scripts/tesis/` y prueba múltiples patrones
2. **Estadísticas detalladas**: Genera estadísticas de éxito/fallo por patrón y por PDF
3. **Extracción de texto**: Extrae y limpia el texto de la primera página del PDF
4. **Prueba de patrones**: Permite probar cualquier patrón regex y ver los resultados
5. **Comparación con BD**: Compara automáticamente los valores extraídos con las facultades en la base de datos
6. **Múltiples patrones**: Prueba automáticamente 11 variaciones del patrón actual
7. **Guardado de resultados**: Guarda ejemplos exitosos y fallidos en `scripts/regex_training/`
8. **Análisis de contexto**: Muestra el contexto del texto donde se encuentran las coincidencias

Ejemplo de uso en batch:
```
1. Ejecutar: python scripts/train_faculty_regex.py --batch
2. El script encuentra automáticamente todos los PDFs en scripts/tesis/
3. Para cada PDF, extrae el texto y prueba 11 patrones diferentes
4. Genera estadísticas detalladas:
   - Tasa de éxito por patrón
   - Mejor resultado por PDF
   - Valores únicos extraídos
5. Guarda resultados en scripts/regex_training/batch_results_*.json
```

Ejemplo de uso interactivo:
```
1. El script solicita la ruta al PDF
2. Extrae el texto de la primera página
3. Muestra las facultades disponibles en la BD
4. Prueba el patrón actual
5. Permite probar nuevos patrones
6. Guarda resultados para análisis posterior
```

Los resultados se guardan en formato JSON en `scripts/regex_training/` para análisis posterior:
- `batch_results_*.json`: Resultados completos del procesamiento en batch
- `result_*.json`: Resultados individuales de pruebas interactivas 
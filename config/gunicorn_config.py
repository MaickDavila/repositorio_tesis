import multiprocessing

# Número de workers (procesos paralelos) basado en núcleos de CPU
workers = multiprocessing.cpu_count() * 2 + 1

# Número de hilos por worker
threads = 2

# Tiempo de espera más largo para las solicitudes (90 segundos)
timeout = 90

# Mantener viva la conexión
keepalive = 5

# Buffer de solicitudes
worker_connections = 1000

# Clase de worker más eficiente para su servidor
worker_class = "gthread"

# Configuración de registro
loglevel = "info"
accesslog = "-"
errorlog = "-"

# Configuración de seguridad
limit_request_line = 4096
limit_request_fields = 100
limit_request_field_size = 8190

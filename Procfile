web: python manage.py migrate --noinput && python manage.py load_initial_data && gunicorn repositorio_tesis.wsgi:application --bind 0.0.0.0:$PORT

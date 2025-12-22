from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.core.exceptions import ValidationError
from gestion_tesis.models import (
    Facultad, TipoTesis, Autor, Asesor, Jurado, PalabraClave
)
import json


@require_http_methods(["POST"])
def crear_facultad(request):
    try:
        data = json.loads(request.body)
        nombre = data.get("name")

        if not nombre:
            return JsonResponse(
                {"status": "error", "message": "El nombre es requerido"}, status=400
            )

        facultad = Facultad.objects.create(nombre=nombre)
        return JsonResponse(
            {
                "status": "success",
                "facultad": {"id": facultad.id, "nombre": facultad.nombre},
            }
        )
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)


@require_http_methods(["POST"])
def crear_tipo_tesis(request):
    try:
        data = json.loads(request.body)
        nombre = data.get("name")

        if not nombre:
            return JsonResponse(
                {"status": "error", "message": "El nombre es requerido"}, status=400
            )

        tipo = TipoTesis.objects.create(nombre=nombre)
        return JsonResponse(
            {"status": "success", "tipo": {"id": tipo.id, "nombre": tipo.nombre}}
        )
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)


@require_http_methods(["POST"])
def crear_autor(request):
    try:
        data = json.loads(request.body)
        apellidos = data.get("apellidos")
        nombres = data.get("nombres")
        dni = data.get("dni")
        email = data.get("email")

        if not all([apellidos, nombres, dni, email]):
            return JsonResponse(
                {"status": "error", "message": "Todos los campos son requeridos"},
                status=400,
            )

        autor = Autor.objects.create(
            apellidos=apellidos, nombres=nombres, dni=dni, correo_electronico=email
        )
        return JsonResponse(
            {
                "status": "success",
                "autor": {"id": autor.id, "nombre_completo": autor.nombre_completo},
            }
        )
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)


@require_http_methods(["POST"])
def crear_asesor(request):
    try:
        data = json.loads(request.body)
        apellidos = data.get("apellidos")
        nombres = data.get("nombres")
        dni = data.get("dni")
        email = data.get("email")
        orcid = data.get("orcid")

        if not all([apellidos, nombres, dni, email]):
            return JsonResponse(
                {"status": "error", "message": "Todos los campos son requeridos"},
                status=400,
            )

        asesor = Asesor.objects.create(
            apellidos=apellidos,
            nombres=nombres,
            dni=dni,
            correo_electronico=email,
            orcid=orcid if orcid else None,
        )
        return JsonResponse(
            {
                "status": "success",
                "asesor": {"id": asesor.id, "nombre_completo": asesor.nombre_completo},
            }
        )
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)


@require_http_methods(["POST"])
def crear_jurado(request):
    try:
        data = json.loads(request.body)
        apellidos = data.get("apellidos")
        nombres = data.get("nombres")
        dni = data.get("dni")
        email = data.get("email")
        especialidad = data.get("especialidad")
        grado = data.get("grado")
        institucion = data.get("institucion")

        if not all([apellidos, nombres, especialidad, grado, institucion]):
            return JsonResponse(
                {"status": "error", "message": "Todos los campos son requeridos"},
                status=400,
            )

        jurado = Jurado.objects.create(
            apellidos=apellidos,
            nombres=nombres,
            dni=dni,
            correo_electronico=email,
            especialidad=especialidad,
            grado_academico=grado,
            institucion=institucion,
        )
        return JsonResponse(
            {
                "status": "success",
                "jurado": {"id": jurado.id, "nombre_completo": jurado.nombre_completo},
            }
        )
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)


@require_http_methods(["POST"])
def crear_palabra_clave(request):
    try:
        data = json.loads(request.body)
        nombre = data.get("nombre")
        descripcion = data.get("descripcion", "")

        if not nombre:
            return JsonResponse(
                {"status": "error", "message": "El nombre es requerido"},
                status=400,
            )

        # Verificar si ya existe una palabra clave con ese nombre
        if PalabraClave.objects.filter(nombre__iexact=nombre).exists():
            return JsonResponse(
                {
                    "status": "error",
                    "message": f"Ya existe una palabra clave con el nombre '{nombre}'"
                },
                status=400,
            )

        palabra_clave = PalabraClave.objects.create(
            nombre=nombre, descripcion=descripcion if descripcion else None
        )
        return JsonResponse(
            {
                "status": "success",
                "palabra_clave": {
                    "id": palabra_clave.id,
                    "nombre": palabra_clave.nombre
                },
            }
        )
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)

"""
Vistas para el wizard de creación de solicitudes en 3 pasos
"""
import json
from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.urls import reverse_lazy
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.http import JsonResponse, HttpResponse

from gestion_tesis.models import SolicitudTesis
from gestion_tesis.forms.solicitud_wizard_forms import (
    Paso1DocumentosForm,
    Paso2MetadatosForm,
    Paso3ConfirmacionForm
)
from gestion_tesis.utils.role_utils import is_facultad, get_user_facultad


class SolicitudWizardMixin(LoginRequiredMixin):
    """Mixin para verificar permisos de facultad"""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('auth:login')

        if not is_facultad(request.user):
            messages.error(
                request, 'Solo los usuarios con rol de facultad pueden acceder a esta sección.')
            return redirect('auth:login')

        return super().dispatch(request, *args, **kwargs)


class SolicitudWizardPaso1View(SolicitudWizardMixin, View):
    """Vista para el Paso 1: Subida de documentos"""

    template_name = 'solicitudes/wizard_paso1.html'

    def get(self, request):
        # Limpiar sesión si es una nueva solicitud
        if 'wizard_data' not in request.session:
            request.session['wizard_data'] = {}

        wizard_data = request.session.get('wizard_data', {})
        documentos_subidos = wizard_data.get('documentos', {})

        form = Paso1DocumentosForm(documentos_sesion=documentos_subidos)
        return render(request, self.template_name, {
            'form': form,
            'paso': 1,
            'documentos_subidos': documentos_subidos,
            'documentos_subidos_json': json.dumps(documentos_subidos)
        })

    def post(self, request):
        wizard_data = request.session.get('wizard_data', {})
        documentos_subidos = wizard_data.get('documentos', {})

        form = Paso1DocumentosForm(
            request.POST,
            request.FILES,
            documentos_sesion=documentos_subidos
        )

        if form.is_valid():
            # Guardar archivos en sesión temporal
            # Mantener archivos existentes si no se suben nuevos
            temp_files = documentos_subidos.copy()

            for field_name in ['tesis_pdf', 'formulario_autorizacion_pdf',
                               'constancia_similitud_pdf', 'acta_conformidad_pdf',
                               'dni_pdf', 'oficio_pdf']:
                if field_name in request.FILES:
                    file = request.FILES[field_name]
                    # Si ya existe un archivo para este campo, eliminarlo
                    if field_name in temp_files:
                        try:
                            default_storage.delete(temp_files[field_name])
                        except:
                            pass
                    # Guardar nuevo archivo en storage temporal
                    file_path = default_storage.save(
                        f"temp/wizard/{request.user.id}/{file.name}",
                        ContentFile(file.read())
                    )
                    temp_files[field_name] = file_path

            wizard_data['documentos'] = temp_files
            request.session['wizard_data'] = wizard_data
            request.session.modified = True

            # Redirigir al paso 2
            return redirect('solicitudes:wizard_paso2')

        return render(request, self.template_name, {
            'form': form,
            'paso': 1,
            'documentos_subidos': documentos_subidos
        })


class SolicitudWizardPaso2View(SolicitudWizardMixin, View):
    """Vista para el Paso 2: Metadatos extraídos (editables)"""

    template_name = 'solicitudes/wizard_paso2.html'

    def get(self, request):
        wizard_data = request.session.get('wizard_data', {})

        if 'documentos' not in wizard_data:
            messages.error(request, 'Por favor, primero sube los documentos.')
            return redirect('solicitudes:wizard_paso1')

        # Si ya se extrajeron los metadatos, cargarlos
        initial_data = {}
        if 'metadatos' in wizard_data:
            metadatos = wizard_data['metadatos']
            initial_data = {
                'titulo': metadatos.get('title', ''),
                'anio_emision': metadatos.get('year', ''),
                'metadatos_json': json.dumps(metadatos)
            }

            # Cargar IDs de autores, asesores y jurados desde metadatos
            autores_ids = []
            if metadatos.get('authors'):
                autores_ids = [a.get('id')
                               for a in metadatos['authors'] if a.get('id')]
            initial_data['autores'] = autores_ids

            asesores_ids = []
            if metadatos.get('advisors'):
                asesores_ids = [a.get('id')
                                for a in metadatos['advisors'] if a.get('id')]
            initial_data['asesores'] = asesores_ids

            jurados_ids = []
            if metadatos.get('jury'):
                jurados_ids = [j.get('id')
                               for j in metadatos['jury'] if j.get('id')]
            initial_data['jurados'] = jurados_ids

        form = Paso2MetadatosForm(initial=initial_data)

        documentos_subidos = wizard_data.get('documentos', {})

        return render(request, self.template_name, {
            'form': form,
            'paso': 2,
            'metadatos_extraidos': 'metadatos' in wizard_data,
            'wizard_data': wizard_data,
            'documentos_subidos': documentos_subidos
        })

    def post(self, request):
        wizard_data = request.session.get('wizard_data', {})

        if 'documentos' not in wizard_data:
            messages.error(request, 'Por favor, primero suba los documentos.')
            return redirect('solicitudes:wizard_paso1')

        form = Paso2MetadatosForm(request.POST)

        if form.is_valid():
            # Guardar metadatos en sesión
            metadatos_json = form.cleaned_data.get('metadatos_json', '{}')
            try:
                metadatos = json.loads(
                    metadatos_json) if metadatos_json else {}
            except json.JSONDecodeError:
                metadatos = {}

            # Actualizar con los valores del formulario
            metadatos['title'] = form.cleaned_data.get('titulo', '')
            metadatos['year'] = form.cleaned_data.get('anio_emision', '')

            # Actualizar autores, asesores y jurados desde el formulario
            autores_seleccionados = form.cleaned_data.get('autores', [])
            metadatos['authors'] = [
                {'id': autor.id, 'full_name': autor.full_name}
                for autor in autores_seleccionados
            ]

            asesores_seleccionados = form.cleaned_data.get('asesores', [])
            metadatos['advisors'] = [
                {'id': asesor.id, 'full_name': asesor.full_name}
                for asesor in asesores_seleccionados
            ]

            jurados_seleccionados = form.cleaned_data.get('jurados', [])
            metadatos['jury'] = [
                {'id': jurado.id, 'full_name': jurado.full_name}
                for jurado in jurados_seleccionados
            ]

            wizard_data['metadatos'] = metadatos
            wizard_data['titulo'] = form.cleaned_data.get('titulo', '')
            wizard_data['anio_emision'] = form.cleaned_data.get(
                'anio_emision', '')
            request.session['wizard_data'] = wizard_data
            request.session.modified = True

            # Redirigir al paso 3
            return redirect('solicitudes:wizard_paso3')

        return render(request, self.template_name, {
            'form': form,
            'paso': 2,
            'metadatos_extraidos': 'metadatos' in wizard_data
        })


class SolicitudWizardExtraerMetadatosView(SolicitudWizardMixin, View):
    """Vista AJAX para extraer metadatos de los documentos subidos"""

    def post(self, request):
        wizard_data = request.session.get('wizard_data', {})

        if 'documentos' not in wizard_data:
            return JsonResponse({
                'success': False,
                'message': 'No se encontraron documentos subidos.'
            }, status=400)

        try:
            # Obtener archivos temporales
            documentos = wizard_data['documentos']

            # Importar el extractor directamente
            from gestion_tesis.utils.pdf_extractor import create_pdf_extractor

            thesis_data = None
            auth_data = None

            # Procesar tesis PDF si existe
            if 'tesis_pdf' in documentos:
                tesis_path = documentos['tesis_pdf']
                tesis_file = default_storage.open(tesis_path, 'rb')
                try:
                    extractor = create_pdf_extractor(tesis_file, "thesis")
                    result = extractor.extract_data()
                    if result.get("status") == "success":
                        thesis_data = result.get("data")
                finally:
                    tesis_file.close()

            # Procesar autorización PDF si existe
            if 'formulario_autorizacion_pdf' in documentos:
                auth_path = documentos['formulario_autorizacion_pdf']
                auth_file = default_storage.open(auth_path, 'rb')
                try:
                    extractor = create_pdf_extractor(
                        auth_file, "authorization")
                    result = extractor.extract_data()
                    if result.get("status") == "success":
                        auth_data = result.get("data")
                finally:
                    auth_file.close()

            # Unificar resultados (similar a la API)
            merged_data = self.merge_results(thesis_data, auth_data)

            if merged_data:
                # Guardar metadatos en sesión
                wizard_data['metadatos'] = merged_data
                request.session['wizard_data'] = wizard_data
                request.session.modified = True

                return JsonResponse({
                    'success': True,
                    'data': merged_data
                })
            else:
                return JsonResponse({
                    'success': False,
                    'message': 'No se pudieron extraer metadatos de los documentos.'
                }, status=400)

        except Exception as e:
            import traceback
            traceback.print_exc()
            return JsonResponse({
                'success': False,
                'message': f'Error al procesar: {str(e)}'
            }, status=500)

    def merge_results(self, thesis_data, auth_data):
        """Une los resultados de ambos documentos, priorizando los datos de la tesis"""
        if not thesis_data and not auth_data:
            return None

        if not thesis_data:
            return auth_data
        if not auth_data:
            return thesis_data

        # Unificar datos (priorizando tesis)
        merged_data = {
            "title": thesis_data.get("title") or auth_data.get("title"),
            "year": thesis_data.get("year") or auth_data.get("year"),
            "faculty": thesis_data.get("faculty") or auth_data.get("faculty"),
            "work_type": thesis_data.get("work_type") or auth_data.get("work_type"),
            "authors": thesis_data.get("authors", []) or auth_data.get("authors", []),
            "advisors": thesis_data.get("advisors", []) or auth_data.get("advisors", []),
            "jury": thesis_data.get("jury", []) or auth_data.get("jury", []),
            "abstracts": thesis_data.get("abstracts", []) or auth_data.get("abstracts", []),
            "new_values": {
                "faculty": thesis_data.get("new_values", {}).get("faculty") or auth_data.get("new_values", {}).get("faculty"),
                "work_type": thesis_data.get("new_values", {}).get("work_type") or auth_data.get("new_values", {}).get("work_type"),
                "authors": list(set(thesis_data.get("new_values", {}).get("authors", []) + auth_data.get("new_values", {}).get("authors", []))),
                "advisors": list(set(thesis_data.get("new_values", {}).get("advisors", []) + auth_data.get("new_values", {}).get("advisors", []))),
                "jury": list(set(thesis_data.get("new_values", {}).get("jury", []) + auth_data.get("new_values", {}).get("jury", []))),
            }
        }

        return merged_data


class SolicitudWizardVerDocumentoView(SolicitudWizardMixin, View):
    """Vista para ver documentos temporales del wizard"""

    def get(self, request):
        wizard_data = request.session.get('wizard_data', {})
        documentos = wizard_data.get('documentos', {})

        file_key = request.GET.get('file')
        if not file_key or file_key not in documentos:
            return HttpResponse('Documento no encontrado', status=404)

        file_path = documentos[file_key]

        try:
            if not default_storage.exists(file_path):
                return HttpResponse('El archivo ya no existe', status=404)

            file_obj = default_storage.open(file_path, 'rb')
            file_content = file_obj.read()
            file_obj.close()

            # Determinar content type
            content_type = 'application/pdf'

            # Obtener nombre del archivo
            filename = file_path.split('/')[-1]

            response = HttpResponse(file_content, content_type=content_type)
            response['Content-Disposition'] = f'inline; filename="{filename}"'
            return response
        except Exception as e:
            import traceback
            traceback.print_exc()
            return HttpResponse(f'Error al cargar el documento: {str(e)}', status=500)


class SolicitudWizardLimpiarView(SolicitudWizardMixin, View):
    """Vista para limpiar todos los archivos temporales y resetear el wizard"""

    def post(self, request):
        wizard_data = request.session.get('wizard_data', {})
        documentos = wizard_data.get('documentos', {})

        # Eliminar archivos del storage
        archivos_eliminados = 0
        for file_path in documentos.values():
            try:
                if default_storage.exists(file_path):
                    default_storage.delete(file_path)
                    archivos_eliminados += 1
            except Exception as e:
                # Continuar aunque falle alguno
                pass

        # Limpiar sesión
        if 'wizard_data' in request.session:
            del request.session['wizard_data']
        request.session.modified = True

        return JsonResponse({
            'success': True,
            'message': f'Se limpiaron {archivos_eliminados} archivo(s) temporal(es).'
        })

    def get(self, request):
        # También permitir GET para facilitar el uso
        return self.post(request)


class SolicitudWizardPaso3View(SolicitudWizardMixin, View):
    """Vista para el Paso 3: Confirmación y envío"""

    template_name = 'solicitudes/wizard_paso3.html'

    def get(self, request):
        wizard_data = request.session.get('wizard_data', {})

        if 'documentos' not in wizard_data or 'metadatos' not in wizard_data:
            messages.error(
                request, 'Por favor, complete todos los pasos anteriores.')
            return redirect('solicitudes:wizard_paso1')

        return render(request, self.template_name, {
            'wizard_data': wizard_data,
            'paso': 3
        })

    def post(self, request):
        wizard_data = request.session.get('wizard_data', {})

        if 'documentos' not in wizard_data or 'metadatos' not in wizard_data:
            messages.error(
                request, 'Por favor, complete todos los pasos anteriores.')
            return redirect('solicitudes:wizard_paso1')

        try:
            # Obtener facultad del usuario
            user_facultad = get_user_facultad(request.user)
            if not user_facultad:
                messages.error(
                    request, 'No tienes una facultad asignada. Contacta al administrador.')
                return redirect('solicitudes:lista')

            # Crear la solicitud
            solicitud = SolicitudTesis.objects.create(
                titulo=wizard_data.get('titulo', ''),
                anio_emision=wizard_data.get('anio_emision', ''),
                facultad=user_facultad,
                usuario_creador=request.user,
                metadatos_json=wizard_data.get('metadatos', {}),
                estado='pendiente'
            )

            # Mover archivos temporales a la solicitud
            documentos = wizard_data['documentos']
            for field_name, file_path in documentos.items():
                if hasattr(solicitud, field_name):
                    # Leer archivo temporal
                    file_obj = default_storage.open(file_path, 'rb')
                    # Asignar al campo de la solicitud
                    getattr(solicitud, field_name).save(
                        file_obj.name.split('/')[-1],
                        file_obj,
                        save=False
                    )
                    # Eliminar archivo temporal
                    default_storage.delete(file_path)

            solicitud.save()

            # Limpiar sesión
            if 'wizard_data' in request.session:
                del request.session['wizard_data']

            messages.success(
                request, 'Solicitud creada exitosamente. Está pendiente de revisión.')
            return redirect('solicitudes:lista')

        except Exception as e:
            import traceback
            traceback.print_exc()
            messages.error(request, f'Error al crear la solicitud: {str(e)}')
            return render(request, self.template_name, {
                'wizard_data': wizard_data,
                'paso': 3
            })

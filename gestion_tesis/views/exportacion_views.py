import os
import uuid
from datetime import datetime
import pandas as pd
from django.views.generic import FormView, ListView, View, DetailView
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import HttpResponse, HttpResponseRedirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q

from gestion_tesis.mixins.base_mixin import BaseMixin
from gestion_tesis.forms.exportacion_form import ExportacionForm
from gestion_tesis.models.exportacion import Exportacion, TesisExportada
from gestion_tesis.models.tesis import Tesis
from gestion_tesis.models.resumen import Resumen


class ExportacionTesisView(BaseMixin, FormView):
    """Vista para exportar tesis en formato Excel para la universidad"""

    template_name = "exportacion/exportacion_form.html"
    form_class = ExportacionForm
    success_url = reverse_lazy("exportacion:lista")

    breadcrumbs = [
        {"title": "Inicio", "url": reverse_lazy("home"), "icon": "fa-home"},
        {"title": "Exportación", "url": None, "icon": "fa-file-export"},
    ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Exportar Tesis"
        context["button_text"] = "Exportar"
        return context

    def form_valid(self, form):
        # Obtener las tesis que cumplen con los criterios
        tesis_para_exportar = form.get_tesis_para_exportar()

        if not tesis_para_exportar.exists():
            messages.warning(
                self.request,
                "No hay tesis que cumplan con los criterios seleccionados.",
            )
            return self.form_invalid(form)

        # Generar el archivo Excel
        try:
            excel_file = self.generar_excel(tesis_para_exportar)

            # Registrar la exportación en la base de datos
            exportacion = Exportacion.objects.create(
                nombre_archivo=excel_file["filename"],
                usuario=self.request.user,
                cantidad_tesis=tesis_para_exportar.count(),
            )

            # Registrar cada tesis exportada
            for tesis in tesis_para_exportar:
                TesisExportada.objects.create(
                    tesis=tesis, exportacion=exportacion)

            # Preparar la respuesta HTTP con el archivo Excel
            response = HttpResponse(
                excel_file["content"],
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            response["Content-Disposition"] = (
                f'attachment; filename="{excel_file["filename"]}"'
            )
            return response

        except Exception as e:
            messages.error(
                self.request, f"Error al generar el archivo Excel: {str(e)}")
            return self.form_invalid(form)

    def generar_excel(self, tesis_queryset):
        """Genera un archivo Excel con los datos de las tesis seleccionadas"""
        # Crear un DataFrame vacío con las columnas requeridas
        columns = [
            "id",
            "collection",
            "dc.contributor.advisor[]",
            "dc.contributor.author[]",
            "dc.date.accessioned",
            "dc.date.available",
            "dc.date.issued",
            "dc.description.abstract[es_PE]",
            "dc.description.abstract[en_US]",
            "dc.description.provenance[en]",
            "dc.format[es_PE]",
            "dc.identifier.other[]",
            "dc.identifier.uri[]",
            "dc.language.iso[es_PE]",
            "dc.publisher.country[es_PE]",
            "dc.publisher[es_PE]",
            "dc.rights.uri[*]",
            "dc.rights[*]",
            "dc.subject.ocde[es_PE]",
            "dc.subject[es_PE]",
            "dc.title[es_PE]",
            "dc.type[es_PE]",
            "renati.advisor.dni",
            "renati.advisor.orcid",
            "renati.author.dni",
            "renati.discipline[es_PE]",
            "renati.juror",
            "renati.level[es_PE]",
            "renati.type[es_PE]",
            "thesis.degree.discipline[es_PE]",
            "thesis.degree.grantor[es_PE]",
            "thesis.degree.name[es_PE]",
        ]

        data = []

        # Procesar cada tesis
        for tesis in tesis_queryset:
            row = {}

            # Información básica
            row["id"] = tesis.id
            row["collection"] = tesis.coleccion.uri

            # Asesores
            asesores = []
            for asesor in tesis.asesores.all():
                asesores.append(f"{asesor.apellidos}, {asesor.nombres}")
            row["dc.contributor.advisor[]"] = "|".join(asesores)

            # Autores
            autores = []
            for autor in tesis.autores.all():
                autores.append(f"{autor.apellidos}, {autor.nombres}")
            row["dc.contributor.author[]"] = "|".join(autores)

            # Fechas (formato ISO)
            fecha_actual = datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
            # row["dc.date.accessioned"] = fecha_actual
            # row["dc.date.available"] = fecha_actual
            row["dc.date.issued"] = f"{tesis.anio_emision}"

            # Resúmenes
            resumenes = Resumen.objects.filter(tesis=tesis)
            resumen_es = resumenes.filter(idioma__icontains="español").first()
            resumen_en = resumenes.filter(idioma__icontains="inglés").first()

            row["dc.description.abstract[es_PE]"] = (
                resumen_es.contenido if resumen_es else ""
            )
            row["dc.description.abstract[en_US]"] = (
                resumen_en.contenido if resumen_en else ""
            )

            # Otros campos
            row["dc.description.provenance[en]"] = (
                f"Submitted by {tesis.autores.first().nombres if tesis.autores.exists() else 'Unknown'} on {fecha_actual}"
            )
            row["dc.format[es_PE]"] = "application/pdf"
            row["dc.identifier.other[]"] = ""
            # Usar el handle si existe, sino generar uno por defecto
            row["dc.identifier.uri[]"] = tesis.handle if tesis.handle else f"https://hdl.handle.net/{tesis.id}"
            row["dc.language.iso[es_PE]"] = "spa"
            row["dc.publisher.country[es_PE]"] = "PE"
            row["dc.publisher[es_PE]"] = "Universidad Nacional de la Amazonia Peruana"
            row["dc.rights.uri[*]"] = tesis.licencia.url if tesis.licencia else ""
            row["dc.rights[*]"] = tesis.tipo_acceso.nombre
            row["dc.subject.ocde[es_PE]"] = tesis.ocde.uri

            # Palabras clave
            palabras_clave = []
            for palabra_clave in tesis.palabras_clave.all():
                palabras_clave.append(palabra_clave.nombre)
            row["dc.subject[es_PE]"] = "|".join(palabras_clave)

            row["dc.title[es_PE]"] = tesis.titulo
            row["dc.type[es_PE]"] = tesis.tipo_publicacion.url

            # Campos RENATI
            # DNI de asesores
            dnis_asesores = []
            for asesor in tesis.asesores.all():
                dnis_asesores.append(asesor.dni)
            row["renati.advisor.dni"] = "|".join(dnis_asesores)

            # ORCID de asesores
            orcids_asesores = []
            for asesor in tesis.asesores.all():
                if asesor.orcid:
                    orcids_asesores.append(asesor.orcid)
            row["renati.advisor.orcid"] = "|".join(orcids_asesores)

            # DNI de autores
            dnis_autores = []
            for autor in tesis.autores.all():
                dnis_autores.append(autor.dni)
            row["renati.author.dni"] = "|".join(dnis_autores)

            row["renati.discipline[es_PE]"] = tesis.disciplina.codigo

            # Jurados
            jurados = []
            for jurado in tesis.jurados.all():
                jurados.append(f"{jurado.apellidos}, {jurado.nombres}")
            row["renati.juror"] = "|".join(jurados)

            print("TESIS: ", type(tesis))

            row["renati.level[es_PE]"] = tesis.grado.uri
            row["renati.type[es_PE]"] = tesis.tipo.uri if tesis.tipo else ""
            row["thesis.degree.discipline[es_PE]"] = tesis.disciplina.nombre
            row["thesis.degree.grantor[es_PE]"] = (
                f"Universidad Nacional de la Amazonia Peruana. {tesis.grado.nombre}"
            )
            row["thesis.degree.name[es_PE]"] = tesis.grado.nombre

            data.append(row)

        # Crear DataFrame
        df = pd.DataFrame(data, columns=columns)

        # Generar nombre de archivo único
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"tesis_exportadas_{timestamp}.xlsx"

        # Crear un objeto BytesIO para guardar el Excel
        import io

        excel_buffer = io.BytesIO()

        # Guardar el DataFrame como Excel
        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Tesis")

        excel_buffer.seek(0)

        return {"content": excel_buffer.getvalue(), "filename": filename}


class ExportacionListView(BaseMixin, ListView):
    """Vista para listar exportaciones realizadas"""

    model = Exportacion
    template_name = "exportacion/exportacion_list.html"
    context_object_name = "exportaciones"
    paginate_by = 10

    breadcrumbs = [
        {"title": "Inicio", "url": reverse_lazy("home"), "icon": "fa-home"},
        {"title": "Exportaciones", "url": None, "icon": "fa-file-export"},
    ]

    def get_queryset(self):
        return Exportacion.objects.all().order_by("-fecha_exportacion")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Obtener la última exportación
        context["ultima_exportacion"] = Exportacion.objects.order_by(
            "-fecha_exportacion"
        ).first()

        # Obtener el total de tesis exportadas (evitando duplicados)
        context["total_tesis_exportadas"] = (
            TesisExportada.objects.values("tesis").distinct().count()
        )

        # Obtener las tesis aprobadas que no han sido exportadas
        tesis_exportadas_ids = TesisExportada.objects.values_list(
            "tesis_id", flat=True
        ).distinct()
        tesis_pendientes = (
            Tesis.objects.filter(estado="aprobada")
            .exclude(id__in=tesis_exportadas_ids)
            .order_by("-fecha_creacion")
        )

        context["tesis_pendientes"] = tesis_pendientes[
            :10
        ]  # Limitar a 10 para la vista previa
        context["tesis_pendientes_count"] = tesis_pendientes.count()

        return context


class ExportarTesisPendientesView(BaseMixin, View):
    """Vista para exportar todas las tesis pendientes de exportación"""

    def post(self, request, *args, **kwargs):
        # Verificar si hay una selección específica de tesis
        selected_tesis_str = request.POST.get("selected_tesis", "")

        if selected_tesis_str:
            # Obtener las tesis seleccionadas por el usuario
            selected_tesis_ids = [
                int(id) for id in selected_tesis_str.split(",") if id.isdigit()
            ]

            if not selected_tesis_ids:
                if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                    return HttpResponse(
                        status=400,
                        content="No se seleccionaron tesis para exportar.",
                        content_type="text/plain",
                    )
                else:
                    messages.warning(
                        request, "No se seleccionaron tesis para exportar."
                    )
                    return HttpResponseRedirect(reverse_lazy("exportacion:lista"))

            # Obtener las tesis seleccionadas que estén aprobadas y no exportadas
            tesis_exportadas_ids = TesisExportada.objects.values_list(
                "tesis_id", flat=True
            ).distinct()
            tesis_pendientes = Tesis.objects.filter(
                id__in=selected_tesis_ids, estado="aprobada"
            ).exclude(id__in=tesis_exportadas_ids)
        else:
            # Obtener todas las tesis pendientes de exportación
            tesis_exportadas_ids = TesisExportada.objects.values_list(
                "tesis_id", flat=True
            ).distinct()
            tesis_pendientes = Tesis.objects.filter(estado="aprobada").exclude(
                id__in=tesis_exportadas_ids
            )

        if not tesis_pendientes.exists():
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                # Si es una solicitud AJAX, devolver un error en formato JSON
                return HttpResponse(
                    status=400,
                    content="No hay tesis pendientes para exportar.",
                    content_type="text/plain",
                )
            else:
                messages.warning(
                    request, "No hay tesis pendientes para exportar.")
                return HttpResponseRedirect(reverse_lazy("exportacion:lista"))

        try:
            # Reutilizar el método para generar Excel desde ExportacionTesisView
            exportacion_view = ExportacionTesisView()
            exportacion_view.request = request
            excel_file = exportacion_view.generar_excel(tesis_pendientes)

            # Registrar la exportación
            exportacion = Exportacion.objects.create(
                nombre_archivo=excel_file["filename"],
                usuario=request.user,
                cantidad_tesis=tesis_pendientes.count(),
            )

            # Registrar cada tesis exportada
            for tesis in tesis_pendientes:
                TesisExportada.objects.create(
                    tesis=tesis, exportacion=exportacion)

            # Preparar la respuesta HTTP
            response = HttpResponse(
                excel_file["content"],
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            response["Content-Disposition"] = (
                f'attachment; filename="{excel_file["filename"]}"'
            )
            return response

        except Exception as e:
            import traceback
            print(traceback.format_exc())
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                # Si es una solicitud AJAX, devolver un error en formato JSON
                return HttpResponse(
                    status=500,
                    content=f"Error al exportar tesis pendientes: {str(e)}",
                    content_type="text/plain",
                )
            else:
                messages.error(
                    request, f"Error al exportar tesis pendientes: {str(e)}")
                return HttpResponseRedirect(reverse_lazy("exportacion:lista"))


class ExportacionDescargarView(BaseMixin, View):
    """Vista para descargar una exportación existente"""

    def get(self, request, *args, **kwargs):
        try:
            # Obtener la exportación
            exportacion = Exportacion.objects.get(id=kwargs["pk"])

            # Obtener las tesis de esta exportación
            tesis_ids = TesisExportada.objects.filter(
                exportacion=exportacion
            ).values_list("tesis_id", flat=True)
            tesis_exportadas = Tesis.objects.filter(id__in=tesis_ids)

            # Regenerar el archivo Excel
            exportacion_view = ExportacionTesisView()
            exportacion_view.request = request
            excel_file = exportacion_view.generar_excel(tesis_exportadas)

            # Preparar la respuesta HTTP
            response = HttpResponse(
                excel_file["content"],
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            response["Content-Disposition"] = (
                f'attachment; filename="{exportacion.nombre_archivo}"'
            )
            return response

        except Exportacion.DoesNotExist:
            messages.error(request, "La exportación solicitada no existe.")
            return HttpResponseRedirect(reverse_lazy("exportacion:lista"))
        except Exception as e:
            messages.error(
                request, f"Error al descargar la exportación: {str(e)}")
            return HttpResponseRedirect(reverse_lazy("exportacion:lista"))


class ExportacionDetalleView(BaseMixin, DetailView):
    """Vista para ver detalles de una exportación"""

    model = Exportacion
    template_name = "exportacion/exportacion_detail.html"
    context_object_name = "exportacion"

    breadcrumbs = [
        {"title": "Inicio", "url": reverse_lazy("home"), "icon": "fa-home"},
        {
            "title": "Exportaciones",
            "url": reverse_lazy("exportacion:lista"),
            "icon": "fa-file-export",
        },
        {"title": "Detalle", "url": None, "icon": "fa-info-circle"},
    ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Obtener las tesis de esta exportación
        tesis_exportadas = TesisExportada.objects.filter(
            exportacion=self.object
        ).select_related("tesis")
        context["tesis_exportadas"] = tesis_exportadas

        return context

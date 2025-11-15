from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import re

from gestion_tesis.serializers.pdf_extractor_serializer import PDFExtractorSerializer
from gestion_tesis.utils.pdf_extractor import create_pdf_extractor


class PDFExtractorAPIView(APIView):
    """
    API para extraer datos de documentos PDF.
    Procesa tanto el documento de tesis como el formulario de autorización
    y unifica los resultados.
    """

    permission_classes = [IsAuthenticated]

    def merge_results(self, thesis_data, auth_data):
        """
        Une los resultados de ambos documentos, priorizando los datos de la tesis
        cuando hay conflictos.
        """
        if not thesis_data and not auth_data:
            return None

        # Si solo hay datos de un tipo, devolver esos datos
        if not thesis_data:
            return auth_data
        if not auth_data:
            return thesis_data

        # Unificar datos
        merged_data = {
            "title": thesis_data.get("title") or auth_data.get("title"),
            "year": thesis_data.get("year") or auth_data.get("year"),
            "faculty": thesis_data.get("faculty") or auth_data.get("faculty"),
            "work_type": thesis_data.get("work_type") or auth_data.get("work_type"),
            "authors": [],
            "advisors": [],
            "jury": [],
            "abstracts": thesis_data.get("abstracts", []),
            "new_values": {
                "faculty": thesis_data.get("new_values", {}).get("faculty")
                or auth_data.get("new_values", {}).get("faculty"),
                "work_type": thesis_data.get("new_values", {}).get("work_type")
                or auth_data.get("new_values", {}).get("work_type"),
                "authors": [],
                "advisors": [],
                "jury": [],
            },
        }

        # Unificar autores
        author_ids = set()
        for author in thesis_data.get("authors", []):
            if author["id"] not in author_ids:
                merged_data["authors"].append(author)
                author_ids.add(author["id"])

        for author in auth_data.get("authors", []):
            if author["id"] not in author_ids:
                merged_data["authors"].append(author)
                author_ids.add(author["id"])

        # Unificar asesores
        advisor_ids = set()
        for advisor in thesis_data.get("advisors", []):
            if advisor["id"] not in advisor_ids:
                merged_data["advisors"].append(advisor)
                advisor_ids.add(advisor["id"])

        for advisor in auth_data.get("advisors", []):
            if advisor["id"] not in advisor_ids:
                merged_data["advisors"].append(advisor)
                advisor_ids.add(advisor["id"])

        # Unificar jurados (solo del formulario de autorización)
        jury_ids = set()
        for jury in auth_data.get("jury", []):
            if jury["id"] not in jury_ids:
                merged_data["jury"].append(jury)
                jury_ids.add(jury["id"])

        # Unificar valores no encontrados, pero filtrar los que ya fueron encontrados
        from gestion_tesis.models import Autor, Asesor, Jurado
        from gestion_tesis.utils.text_normalizer import normalize_text_preserve_accents, normalize_text
        
        # Función auxiliar para validar nombres (evitar títulos como "DR.")
        def is_valid_name(name):
            if not name or len(name.strip()) < 3:
                return False
            name_upper = name.strip().upper()
            invalid = ["DR.", "DR", "ECON.", "ECON", "ING.", "ING", "LIC.", "LIC", 
                      "MAG.", "MAG", "MSC.", "MSC", "PHD.", "PHD", "PROF.", "PROF"]
            if name_upper in invalid:
                return False
            return bool(re.search(r'[A-ZÁÉÍÓÚÑ]', name_upper))
        
        # Función auxiliar para limpiar títulos
        def clean_name_from_titles(name):
            if not name:
                return ""
            name_clean = name.strip()
            titles = [r"^DR\.?\s+", r"^ECON\.?\s+", r"^ING\.?\s+", r"^LIC\.?\s+",
                     r"^MAG\.?\s+", r"^MSC\.?\s+", r"^PHD\.?\s+", r"^PROF\.?\s+"]
            for title_pattern in titles:
                name_clean = re.sub(title_pattern, "", name_clean, flags=re.IGNORECASE)
            return name_clean.strip()
        
        # Filtrar autores en new_values que ya fueron encontrados
        new_authors = []
        found_author_names = {author["full_name"] for author in merged_data["authors"]}
        found_author_ids = {author["id"] for author in merged_data["authors"]}
        
        for author_name in set(
                thesis_data.get("new_values", {}).get("authors", [])
                + auth_data.get("new_values", {}).get("authors", [])
        ):
            # Validar que no sea solo un título
            if not is_valid_name(author_name):
                continue
                
            # Verificar si este nombre corresponde a un autor ya encontrado
            is_found = False
            
            # Comparar con nombres encontrados
            author_name_normalized = normalize_text_preserve_accents(author_name)
            for found_name in found_author_names:
                found_name_normalized = normalize_text_preserve_accents(found_name)
                if author_name_normalized == found_name_normalized:
                    is_found = True
                    break
            
            # Si no se encontró con tildes, intentar sin tildes
            if not is_found:
                author_name_no_accents = normalize_text(author_name)
                for found_name in found_author_names:
                    found_name_no_accents = normalize_text(found_name)
                    if author_name_no_accents == found_name_no_accents:
                        is_found = True
                        break
            
            # También verificar directamente en la BD por si acaso
            if not is_found:
                author = Autor.get_by_full_name(author_name)
                if author and author.id in found_author_ids:
                    is_found = True
            
            if not is_found:
                new_authors.append(author_name)
        
        merged_data["new_values"]["authors"] = new_authors
        
        # Filtrar asesores en new_values que ya fueron encontrados
        new_advisors = []
        found_advisor_names = {advisor["full_name"] for advisor in merged_data["advisors"]}
        found_advisor_ids = {advisor["id"] for advisor in merged_data["advisors"]}
        
        for advisor_name in set(
                thesis_data.get("new_values", {}).get("advisors", [])
                + auth_data.get("new_values", {}).get("advisors", [])
        ):
            # Validar que no sea solo un título
            if not is_valid_name(advisor_name):
                continue
            
            # Limpiar títulos del nombre
            advisor_name_clean = clean_name_from_titles(advisor_name)
            
            # Si después de limpiar no es válido, saltar
            if not is_valid_name(advisor_name_clean):
                continue
            
            is_found = False
            
            # Comparar el nombre limpio con los encontrados
            advisor_name_normalized = normalize_text_preserve_accents(advisor_name_clean)
            for found_name in found_advisor_names:
                found_name_normalized = normalize_text_preserve_accents(found_name)
                if advisor_name_normalized == found_name_normalized:
                    is_found = True
                    break
            
            if not is_found:
                advisor_name_no_accents = normalize_text(advisor_name_clean)
                for found_name in found_advisor_names:
                    found_name_no_accents = normalize_text(found_name)
                    if advisor_name_no_accents == found_name_no_accents:
                        is_found = True
                        break
            
            if not is_found:
                advisor = Asesor.get_by_full_name(advisor_name_clean)
                if advisor and advisor.id in found_advisor_ids:
                    is_found = True
            
            if not is_found:
                new_advisors.append(advisor_name_clean)
        
        merged_data["new_values"]["advisors"] = new_advisors
        
        # Filtrar jurados en new_values que ya fueron encontrados
        new_jury = []
        found_jury_names = {jury["full_name"] for jury in merged_data["jury"]}
        found_jury_ids = {jury["id"] for jury in merged_data["jury"]}
        
        for jury_name in set(
                thesis_data.get("new_values", {}).get("jury", [])
                + auth_data.get("new_values", {}).get("jury", [])
        ):
            # Validar que no sea solo un título
            if not is_valid_name(jury_name):
                continue
            
            # Limpiar títulos del nombre
            jury_name_clean = clean_name_from_titles(jury_name)
            
            # Si después de limpiar no es válido, saltar
            if not is_valid_name(jury_name_clean):
                continue
            
            is_found = False
            
            jury_name_normalized = normalize_text_preserve_accents(jury_name_clean)
            for found_name in found_jury_names:
                found_name_normalized = normalize_text_preserve_accents(found_name)
                if jury_name_normalized == found_name_normalized:
                    is_found = True
                    break
            
            if not is_found:
                jury_name_no_accents = normalize_text(jury_name_clean)
                for found_name in found_jury_names:
                    found_name_no_accents = normalize_text(found_name)
                    if jury_name_no_accents == found_name_no_accents:
                        is_found = True
                        break
            
            if not is_found:
                jury = Jurado.get_by_full_name(jury_name_clean)
                if jury and jury.id in found_jury_ids:
                    is_found = True
            
            if not is_found:
                new_jury.append(jury_name_clean)
        
        merged_data["new_values"]["jury"] = new_jury

        return merged_data

    def post(self, request, *args, **kwargs):
        """
        Procesa los archivos PDF y extrae su información.

        Parámetros:
        - tesis_pdf: Archivo PDF de la tesis
        - autorizacion_pdf: Archivo PDF del formulario de autorización

        Returns:
        - 200: Datos extraídos exitosamente
        - 400: Error en la validación o procesamiento
        - 401: No autenticado
        """
        serializer = PDFExtractorSerializer(data=request.data)

        if serializer.is_valid():
            try:
                thesis_data = None
                auth_data = None
                temp_files = []

                # Procesar tesis si existe
                if "tesis_pdf" in request.FILES:
                    tesis_file = request.FILES["tesis_pdf"]
                    tesis_path = default_storage.save(
                        f"temp/{tesis_file.name}", ContentFile(tesis_file.read())
                    )
                    temp_files.append(tesis_path)

                    extractor = create_pdf_extractor(tesis_file, "thesis")
                    result = extractor.extract_data()
                    if result["status"] == "success":
                        thesis_data = result["data"]

                # Procesar autorización si existe
                if "autorizacion_pdf" in request.FILES:
                    auth_file = request.FILES["autorizacion_pdf"]
                    auth_path = default_storage.save(
                        f"temp/{auth_file.name}", ContentFile(auth_file.read())
                    )
                    temp_files.append(auth_path)

                    extractor = create_pdf_extractor(auth_file, "authorization")
                    result = extractor.extract_data()
                    if result["status"] == "success":
                        auth_data = result["data"]

                # Eliminar archivos temporales
                for path in temp_files:
                    default_storage.delete(path)

                # Unificar resultados
                merged_data = self.merge_results(thesis_data, auth_data)

                if merged_data:
                    return Response(
                        {"status": "success", "data": merged_data},
                        status=status.HTTP_200_OK,
                    )
                else:
                    return Response(
                        {
                            "status": "error",
                            "message": "No se pudieron extraer datos de los archivos",
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            except Exception as e:
                return Response(
                    {
                        "status": "error",
                        "message": "Error al procesar los archivos",
                        "error": str(e),
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

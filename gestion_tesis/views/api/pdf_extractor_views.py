from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile

from gestion_tesis.serializers.pdf_extractor_serializer import PDFExtractorSerializer


class PDFExtractorAPIView(APIView):
    """
    API para extraer datos de documentos PDF.
    Soporta dos tipos de documentos:
    - thesis: Para extraer datos de tesis
    - authorization: Para extraer datos de formularios de autorización
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        """
        Procesa un archivo PDF y extrae su información.

        Parámetros:
        - pdf_file: Archivo PDF a procesar
        - document_type: Tipo de documento ('thesis' o 'authorization')

        Returns:
        - 200: Datos extraídos exitosamente
        - 400: Error en la validación o procesamiento
        - 401: No autenticado
        """
        serializer = PDFExtractorSerializer(data=request.data)

        if serializer.is_valid():
            try:
                # Guardar el archivo temporalmente
                pdf_file = request.FILES["pdf_file"]
                path = default_storage.save(
                    f"temp/{pdf_file.name}", ContentFile(pdf_file.read())
                )

                # Procesar el archivo
                result = serializer.extract_data()

                # Eliminar el archivo temporal
                default_storage.delete(path)

                return Response(result, status=status.HTTP_200_OK)

            except Exception as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

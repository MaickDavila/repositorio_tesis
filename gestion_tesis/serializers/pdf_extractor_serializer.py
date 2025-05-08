from rest_framework import serializers
from gestion_tesis.utils.pdf_extractor import create_pdf_extractor


class PDFExtractorSerializer(serializers.Serializer):
    """Serializer para el extractor de PDF"""

    pdf_file = serializers.FileField(required=True)
    document_type = serializers.ChoiceField(
        choices=["thesis", "authorization"],
        required=True,
        help_text="Tipo de documento a procesar: 'thesis' para tesis o 'authorization' para formulario de autorización",
    )

    def validate_document_type(self, value):
        """Valida que el tipo de documento sea válido"""
        if value not in ["thesis", "authorization"]:
            raise serializers.ValidationError(
                "El tipo de documento debe ser 'thesis' o 'authorization'"
            )
        return value

    def extract_data(self):
        """Extrae los datos del PDF usando el extractor apropiado"""
        try:
            extractor = create_pdf_extractor(
                self.validated_data["pdf_file"], self.validated_data["document_type"]
            )
            return extractor.extract_data()
        except Exception as e:
            raise serializers.ValidationError(f"Error al procesar el PDF: {str(e)}")

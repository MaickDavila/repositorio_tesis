from rest_framework import serializers
from gestion_tesis.utils.pdf_extractor import create_pdf_extractor


class PDFExtractorSerializer(serializers.Serializer):
    """Serializer para el extractor de PDF"""

    tesis_pdf = serializers.FileField(required=False, allow_null=True)
    autorizacion_pdf = serializers.FileField(required=False, allow_null=True)

    def validate(self, attrs):
        """
        Valida que al menos uno de los archivos esté presente
        """
        if not attrs.get("tesis_pdf") and not attrs.get("autorizacion_pdf"):
            raise serializers.ValidationError(
                {
                    "non_field_errors": [
                        "Debe proporcionar al menos un archivo PDF (tesis o autorización)"
                    ]
                }
            )
        return attrs

    def extract_data(self):
        """Extrae los datos del PDF usando el extractor apropiado"""
        try:
            extractor = create_pdf_extractor(self.validated_data["tesis_pdf"], "thesis")
            return extractor.extract_data()
        except Exception as e:
            raise serializers.ValidationError(f"Error al procesar el PDF: {str(e)}")

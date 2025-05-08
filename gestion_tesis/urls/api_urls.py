from django.urls import include, path
from gestion_tesis.views.api.pdf_extractor_views import PDFExtractorAPIView

app_name = "api"

urlpatterns = [
    path("extract-pdf/", PDFExtractorAPIView.as_view(), name="extract_pdf"),
    path("", include("gestion_tesis.urls.api.crear_entidades_urls")),
]

"""
Patrones de expresiones regulares para la extracción de datos de documentos PDF.
"""

# Patrones para datos personales
DNI_PATTERNS = [
    r"Documento de identidad:\s*(\d{8})",
    r"DNI, pasaporte, cédula de extranjería\s*:?\s*(\d{8})",
    r"(?:DNI|Documento)\s*:?\s*(\d{8})",
    r"Autor \d+:.*?Documento de identidad:\s*(\d{8})",
    r"Documento de identidad:\s*(\d{8})",
    r"Autor \d+:.*?(\d{8})\s*(?:Documento de identidad|Firma)",
    r"(?:Documento|DNI|Identidad).*?(\d{8})",
    r"(?:^|\s)(\d{8})(?:\s|$)",
]

PHONE_PATTERNS = [
    r"Teléfono fijo y/o celular\s*:?\s*(\d[\d\s]+?)(?=(?:Correo|Autor|\d{8}|$))",
    r"Teléfono fijo y/o cellular\s*:?\s*(\d[\d\s]+?)(?=(?:Correo|Autor|\d{8}|$))",
    r"Tel[ée]fono\s*:?\s*(\d[\d\s]+?)(?=(?:Correo|Autor|\d{8}|$))",
    r"(?:Tel[ée]fono|Celular)[^:]*:?\s*(\d[\d\s]+?)(?=(?:Correo|Autor|\d{8}|$))",
    r"Apellidos y nombres[^0-9]*(\d{9,12})(?=\s*(?:Teléfono|Correo))",
    r"(?:^|\s)(\d{9,12})(?=\s*(?:Teléfono|Correo))",
]

EMAIL_PATTERNS = [
    r"Correo electrónico\s*:?\s*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})",
    r"Correo electrónico([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})",
    r"Correo electrónico([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\s",
    r"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\s*Correo electrónico",
]

NAME_PATTERNS = [
    r"Autor \d+:\s*([A-ZÁÉÍÓÚÑ\s]+?)(?=Apellidos y nombres)",
    r"(?:Autor \d+:|)Apellidos y nombres\s*:?\s*([A-ZÁÉÍÓÚÑ\s,]+?)(?=(?:Teléfono|Documento|Correo|Autor|\d\.|$))",
    r"Autor \d+:\s*([A-ZÁÉÍÓÚÑ\s,]+?)(?=Documento|Firma|$)",
]

# Patrones para datos de tesis
THESIS_PATTERNS = {
    "faculty": r"FACULTAD DE ([\w\s]+?) (ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL)",
    "school": r"(?:ESCUELA PROFESIONAL DE|MAESTRÍA EN|DOCTORADO EN) ([\w\s]+?) TESIS",
    "work_type": r"(TESIS|TRABAJO DE INVESTIGACIÓN|PROYECTO DE INVESTIGACIÓN)",
    "title": r"(?:TESIS|TRABAJO DE INVESTIGACIÓN|PROYECTO DE INVESTIGACIÓN)\s+(.*?)\s+PARA OPTAR",
    "degree": r"(?:PARA OPTAR EL TÍTULO PROFESIONAL DE|PARA OPTAR EL GRADO ACADÉMICO DE) ([\w\s]+?) PRESENTADO",
    "authors": r"PRESENTADO POR: ([\w\s]+?) (ASESORE|ASESOR|ASESORES)",
    "advisors": r"(?:ASESORES:|ASESOR:|ASESORE:) (.*?) IQUITOS",
    "year": r"\b(20\d{2})\b"
}

# Patrones para resúmenes
SUMMARY_PATTERNS = {
    "RESUMEN": [
        r"PALABRAS?\s+CLAVES?:?",
        r"TÉRMINOS?\s+CLAVES?:?",
        r"OBJETIVO\s+GENERAL:?"
    ],
    "ABSTRACT": [
        r"KEYWORDS?:?",
        r"KEY\s+WORDS?:?"
    ],
    "RESUMO": [
        r"PALAVRAS?\s+CHAVES?:?",
        r"TERMOS?\s+CHAVES?:?",
        "PALAVRAS?-?CHAVE",
        "TERMOS?-?CHAVE"
    ],
    "RÉSUMÉ": [
        r"MOTS?\s+CLÉS?:?",
        r"TERMES?\s+CLÉS?:?"
    ],
    "ZUSAMMENFASSUNG": [
        r"SCHLÜSSELWÖRTER:?",
        r"SCHLAGWÖRTER:?"
    ],
}

# Patrones para asesores y jurados
ADVISOR_PATTERNS = {
    "first_advisor": {
        "name": r"^[\s]*([A-ZÑ\s]+?)[\s]+Apellidos y nombres",
        "email": r"Correo electrónico\s*:?\s*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})",
        "phone": r"Teléfono fijo y/o celular\s*:?\s*(\d[\d\s]*\d+)",
        "dni": r"DNI, pasaporte, cédula de extranjería\s*:?\s*(\d{8})",
        "orcid": r"ORCID\s*:?\s*(?:https://orcid.org/)?((?:\d{4}-\d{4}-\d{4}-\d{4}|\d{3}-\d{4}-\d{4}-\d{4}|\d[\d\s-]+\d))"
    },
    "other_advisors": {
        "name": r"Apellidos y nombres\s*:?\s*([A-ZÑ\s,ÁÉÍÓÚ]+?)(?=\s+Correo)",
        "email": r"Correo electrónico\s*:?\s*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})",
        "phone": r"Teléfono fijo y/o celular\s*:?\s*(\d[\d\s]*\d+)",
        "dni": r"DNI, pasaporte, cédula de extranjería\s*:?\s*(\d{8})",
        "orcid": r"ORCID\s*:?\s*(?:https://orcid.org/)?((?:\d{4}-\d{4}-\d{4}-\d{4}|\d{3}-\d{4}-\d{4}-\d{4}|\d[\d\s-]+\d))"
    }
}

JURY_PATTERNS = {
    "name": [
        # Patrón para nombres que vienen antes del DNI
        r"([A-ZÁÉÍÓÚÑ\s,]+?)\s*Apellidos y nombres",
        # Patrón para nombres que vienen después de "Apellidos y nombres"
        r"Apellidos y nombres\s*:?\s*([A-ZÁÉÍÓÚÑ\s,]+?)\s*(?:DNI|$)"
    ],
    "dni": [
        # DNI después de la frase
        r"DNI,\s*pasaporte,\s*cédula de extranjería\s*:?\s*(\d{8})",
        # DNI antes de la frase
        r"(\d{8})\s*DNI,\s*pasaporte,\s*cédula de extranjería",
        # Otros formatos comunes
        r"DNI[,]?\s*N[º°]\s*(\d{8})",
        r"DNI\s*(?:N[º°])?\s*(\d{8})",
        r"DNI[,]?\s*[Nn][°º]?\s*(\d{8})"
    ]
}

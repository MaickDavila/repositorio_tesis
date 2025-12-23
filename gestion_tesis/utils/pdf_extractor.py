"""
Módulo para la extracción de datos de documentos PDF.
"""

import os
import re
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Union, Tuple

import pdfplumber
from gestion_tesis.utils.regex_patterns import (
    ADVISOR_PATTERNS,
    DNI_PATTERNS,
    EMAIL_PATTERNS,
    JURY_PATTERNS,
    NAME_PATTERNS,
    PHONE_PATTERNS,
    SUMMARY_PATTERNS,
    THESIS_PATTERNS,
)
from gestion_tesis.models import Facultad, TipoTesis, Autor, Asesor, Jurado


class PDFExtractorBase(ABC):
    """Clase base para la extracción de datos de PDFs."""

    def __init__(self, pdf_file):
        """
        Inicializa el extractor de PDF.

        Args:
            pdf_file: Puede ser una ruta al archivo (str) o un UploadedFile de Django
        """
        self.pdf_file = pdf_file
        self.extracted_data = {}

    def clean_text(self, text: str) -> str:
        """
        Limpia el texto extraído del PDF.

        Args:
            text (str): Texto a limpiar

        Returns:
            str: Texto limpio
        """
        return re.sub(r"\s+", " ", text).strip().replace("_", "")

    def extract_with_patterns(self, text: str, patterns: List[str]) -> List[str]:
        """
        Extrae datos usando una lista de patrones regex.

        Args:
            text (str): Texto donde buscar
            patterns (List[str]): Lista de patrones regex

        Returns:
            List[str]: Lista de coincidencias únicas encontradas
        """
        results = set()
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                value = match.group(1).strip()
                if value:
                    results.add(value)
        return list(results)

    def extract_field(self, text: str, pattern: str) -> Optional[str]:
        """
        Extrae un campo específico usando un patrón regex.

        Args:
            text (str): Texto donde buscar
            pattern (str): Patrón regex

        Returns:
            Optional[str]: Valor extraído o None si no se encuentra
        """
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = match.group(1).strip()
            # Limpiar espacios, guiones iniciales/finales y caracteres especiales
            value = value.strip("- ")
            value = re.sub(r'[_\s"\u201C\u201D\u0022]+', " ", value).strip()

            # Limpiar palabras comunes que no son parte del nombre de la facultad
            # Estas palabras suelen aparecer después del nombre de la facultad
            words_to_remove = [
                r'\bSEGUNDA\s+ESPECIALIDAD\b',
                r'\bESPECIALIDAD\b',
                r'\bPROFESIONAL\b',
                r'\bACADÉMICA\b',
                r'\bUNIVERSITARIA\b',
            ]
            for word_pattern in words_to_remove:
                value = re.sub(word_pattern, '', value, flags=re.IGNORECASE)

            # Normalizar espacios múltiples
            value = re.sub(r'\s+', ' ', value).strip()

            return value if value else None
        return None

    def _is_valid_name(self, name: str) -> bool:
        """
        Valida si un nombre es válido (no es solo un título o prefijo).

        Args:
            name (str): Nombre a validar

        Returns:
            bool: True si es un nombre válido, False si es solo un título/prefijo
        """
        if not name or not name.strip():
            return False

        name_upper = name.strip().upper()

        # Lista de títulos/prefijos comunes que no son nombres válidos
        invalid_prefixes = [
            "DR.", "DR", "DOCTOR", "DOCTORA",
            "ECON.", "ECON", "ECONOMISTA",
            "ING.", "ING", "INGENIERO", "INGENIERA",
            "LIC.", "LIC", "LICENCIADO", "LICENCIADA",
            "MAG.", "MAG", "MAGISTER", "MAGÍSTER",
            "MSC.", "MSC", "MASTER",
            "PHD.", "PHD", "PH.D", "PH.D.",
            "PROF.", "PROF", "PROFESOR", "PROFESORA",
            "SR.", "SR", "SEÑOR",
            "SRA.", "SRA", "SEÑORA",
            "SRTA.", "SRTA", "SEÑORITA",
        ]

        # Verificar si el nombre completo es solo un título
        if name_upper in invalid_prefixes:
            return False

        # Verificar si el nombre empieza con un título seguido de punto o espacio
        for prefix in invalid_prefixes:
            if name_upper.startswith(prefix + ".") or name_upper.startswith(prefix + " "):
                # Si después del título solo hay espacios o está vacío, no es válido
                remaining = name_upper[len(prefix):].strip()
                if not remaining or len(remaining) < 3:
                    return False

        # El nombre debe tener al menos 3 caracteres y al menos una letra
        if len(name.strip()) < 3:
            return False

        # Debe contener al menos una letra (no solo números o símbolos)
        if not re.search(r'[A-ZÁÉÍÓÚÑ]', name_upper):
            return False

        return True

    def _clean_name_from_titles(self, name: str) -> str:
        """
        Limpia un nombre removiendo títulos y prefijos comunes.

        Args:
            name (str): Nombre a limpiar

        Returns:
            str: Nombre limpio sin títulos
        """
        if not name:
            return ""

        name_clean = name.strip()

        # Lista de títulos/prefijos a remover (con regex)
        titles = [
            r"^DR\.?\s+",
            r"^DOCTOR\.?\s+",
            r"^DOCTORA\.?\s+",
            r"^ECON\.?\s+",
            r"^ECONOMISTA\.?\s+",
            r"^ING\.?\s+",
            r"^INGENIERO\.?\s+",
            r"^INGENIERA\.?\s+",
            r"^LIC\.?\s+",
            r"^LICENCIADO\.?\s+",
            r"^LICENCIADA\.?\s+",
            r"^MAG\.?\s+",
            r"^MAGISTER\.?\s+",
            r"^MAGÍSTER\.?\s+",
            r"^MSC\.?\s+",
            r"^MASTER\.?\s+",
            r"^PHD\.?\s+",
            r"^PH\.D\.?\s+",
            r"^PROF\.?\s+",
            r"^PROFESOR\.?\s+",
            r"^PROFESORA\.?\s+",
            r"^SR\.?\s+",
            r"^SEÑOR\.?\s+",
            r"^SRA\.?\s+",
            r"^SEÑORA\.?\s+",
            r"^SRTA\.?\s+",
            r"^SEÑORITA\.?\s+",
        ]

        for title_pattern in titles:
            name_clean = re.sub(title_pattern, "",
                                name_clean, flags=re.IGNORECASE)

        return name_clean.strip()

    @abstractmethod
    def extract_data(self) -> Dict[str, Union[str, List[str], Dict]]:
        """
        Método abstracto para extraer datos del PDF.

        Returns:
            Dict: Datos extraídos
        """
        pass


class PersonDataExtractor:
    """Clase para extraer datos personales de documentos PDF."""

    @staticmethod
    def extract_dni(text: str) -> List[str]:
        """Extrae números de DNI del texto."""
        dnis = []
        seen_dnis = set()

        for pattern in DNI_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                dni = match.group(1).strip()
                dni = re.sub(r"\s+", "", dni)
                if (
                    dni.isdigit()
                    and len(dni) == 8
                    and not dni.startswith("20")
                    and dni not in seen_dnis
                ):
                    dnis.append(dni)
                    seen_dnis.add(dni)
        return dnis

    @staticmethod
    def extract_phone(text: str) -> List[str]:
        """Extrae números de teléfono del texto."""
        phones = []
        seen_phones = set()

        for pattern in PHONE_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                phone = match.group(1).strip()
                phone = re.sub(r"\s+", "", phone)
                if (
                    phone.isdigit()
                    and 9 <= len(phone) <= 12
                    and phone not in seen_phones
                ):
                    phones.append(phone)
                    seen_phones.add(phone)
        return phones

    @staticmethod
    def extract_email(text: str) -> List[str]:
        """Extrae direcciones de correo electrónico del texto."""
        emails = []
        seen_emails = set()

        for pattern in EMAIL_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                email = match.group(1).strip()
                email = re.sub(r"\s+", "", email)
                if "@" in email and "." in email and email not in seen_emails:
                    emails.append(email)
                    seen_emails.add(email)
        return emails

    @staticmethod
    def extract_full_name(text: str) -> List[str]:
        """Extrae nombres completos del texto."""
        authors = []

        for pattern in NAME_PATTERNS:
            matches = re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE)
            for match in matches:
                name = match.group(1).strip()
                if (
                    name
                    and not name.isspace()
                    and len(name) > 2
                    and not name.startswith("Autor")
                    and not name.lower().startswith("apellidos")
                ):
                    name = " ".join(name.split())
                    authors.append(name)

        return list(dict.fromkeys(filter(None, authors)))


class ThesisExtractor(PDFExtractorBase):
    """Clase para extraer datos de tesis."""

    def extract_data(self) -> Dict[str, Union[str, List[str], Dict]]:
        """Extrae datos de una tesis."""
        try:
            with pdfplumber.open(self.pdf_file) as pdf:
                first_page_text = self.clean_text(pdf.pages[0].extract_text())
                print("Primera página extraída:", first_page_text)

            # Extraer datos básicos de la tesis
            data = {
                "title": None,
                "year": None,
                "faculty": None,
                "faculty_name": None,
                "work_type": None,
                "work_type_name": None,
                "authors": [],
                "author_names": None,
                "advisors": [],
                "advisor_names": None,
                "jury": [],
                "jury_names": None,
                "abstracts": [],
                "new_values": {
                    "faculty": None,
                    "work_type": None,
                    "authors": [],
                    "advisors": [],
                    "jury": [],
                },
            }
            for key, pattern in THESIS_PATTERNS.items():
                value = self.extract_field(first_page_text, pattern)
                if value:
                    data[key] = value
                    if key == "faculty":
                        data["faculty_name"] = value
                    elif key == "work_type":
                        data["work_type_name"] = value

            # Procesar año
            year_matches = re.findall(THESIS_PATTERNS["year"], first_page_text)
            data["year"] = year_matches[-1] if year_matches else None
            print("Año extraído:", data["year"])

            # Obtener objetos relacionados
            faculty = None
            if data.get("faculty"):
                print("Faculty:", data["faculty"])
                faculty = Facultad.get_by_name(data["faculty"])
                print("Facultad encontrada:", faculty)
                if not faculty:
                    data["new_values"]["faculty"] = data["faculty"]

            work_type = None
            if data.get("work_type"):
                work_type = TipoTesis.get_by_name(data["work_type"])
                print("Tipo de tesis encontrado:", work_type)
                if not work_type:
                    data["new_values"]["work_type"] = data["work_type"]

            # Procesar autores y asesores
            authors = []
            if data.get("authors"):
                authors = [a.strip()
                           for a in data["authors"].split(",") if a.strip()]
                print("Autores encontrados:", authors)

            advisors = []
            if data.get("advisors"):
                advisors = [a.strip()
                            for a in data["advisors"].split(",") if a.strip()]
                print("Asesores encontrados:", advisors)

            # Convertir a objetos del modelo
            author_list = []
            for author_name in authors:
                # Validar que el nombre no sea solo un título/prefijo
                if not self._is_valid_name(author_name):
                    continue

                author = Autor().get_by_full_name(author_name)
                if author:
                    author_list.append(
                        {"id": author.id, "full_name": author.full_name})
                    print(f"Autor encontrado: {author.full_name}")
                else:
                    data["new_values"]["authors"].append(author_name)

            advisor_list = []
            for advisor_name in advisors:
                # Validar que el nombre no sea solo un título/prefijo
                if not self._is_valid_name(advisor_name):
                    continue

                # Limpiar prefijos/títulos del nombre
                advisor_name_clean = self._clean_name_from_titles(advisor_name)

                advisor = Asesor().get_by_full_name(advisor_name_clean)
                if advisor:
                    advisor_list.append(
                        {"id": advisor.id, "full_name": advisor.full_name}
                    )
                    print(f"Asesor encontrado: {advisor.full_name}")
                else:
                    # Solo agregar a new_values si el nombre limpio es válido
                    if self._is_valid_name(advisor_name_clean):
                        data["new_values"]["advisors"].append(
                            advisor_name_clean)

            # Extraer resúmenes
            abstracts = []
            try:
                summaries = self.extract_summary()
                abstracts = [
                    abstract["text"].strip()
                    for abstract in summaries
                    if abstract["text"].strip()
                ]
                print("Resúmenes encontrados:", len(abstracts))
            except Exception as e:
                print("Error al extraer resúmenes:", str(e))

            # Construir resultado estandarizado
            self.extracted_data = {
                "title": data.get("title"),
                "year": data.get("year"),
                "faculty": (
                    {"id": faculty.id, "name": faculty.nombre} if faculty else None
                ),
                "work_type": (
                    {"id": work_type.id, "name": work_type.nombre}
                    if work_type
                    else None
                ),
                "authors": author_list,
                "advisors": advisor_list,
                "jury": [],
                "abstracts": abstracts,
                "new_values": data["new_values"],
            }

            return {"status": "success", "data": self.extracted_data}

        except Exception as e:
            import traceback

            traceback.print_exc()
            return {
                "status": "error",
                "message": "Error al procesar el PDF",
                "error": str(e),
            }

    def extract_summary(self) -> List[Dict[str, Union[int, str]]]:
        """Extrae los resúmenes de la tesis."""
        with pdfplumber.open(self.pdf_file) as pdf:
            total_pages = min(len(pdf.pages), 20)
            summaries = []

            # Encontrar página de índice
            index_page = next(
                (
                    i
                    for i in range(total_pages)
                    if "ÍNDICE" in (pdf.pages[i].extract_text() or "")
                ),
                None,
            )

            if index_page is not None:
                for i in range(index_page + 1, total_pages):
                    text = pdf.pages[i].extract_text()

                    # Buscar resumen en español por OBJETIVO GENERAL
                    if "OBJETIVO GENERAL" in text.upper() and not any(
                        s["language"] == "RESUMEN" for s in summaries
                    ):
                        summary_text = text
                        # Si hay ABSTRACT después, usarlo como delimitador
                        if "ABSTRACT" in text.upper():
                            summary_text = text.split("ABSTRACT")[0]

                        # Encontrar la primera ocurrencia de palabra clave
                        min_pos = len(summary_text)
                        for pattern in SUMMARY_PATTERNS["RESUMEN"]:
                            match = re.search(pattern, summary_text.upper())
                            if match:
                                min_pos = min(min_pos, match.start())
                                break

                        summaries.append(
                            {
                                "page": i,
                                "text": summary_text[:min_pos].strip(),
                                "language": "RESUMEN",
                            }
                        )

                    # Buscar otros resúmenes por título
                    for summary_word, keyword_patterns in SUMMARY_PATTERNS.items():
                        if summary_word in text.upper() and not any(
                            s["language"] == summary_word for s in summaries
                        ):
                            parts = text.split(summary_word, 1)
                            if len(parts) > 1:
                                summary_text = parts[1].strip()

                                # Encontrar la primera ocurrencia de palabra clave
                                min_pos = len(summary_text)
                                for pattern in keyword_patterns:
                                    match = re.search(
                                        pattern, summary_text.upper())
                                    if match:
                                        min_pos = min(min_pos, match.start())
                                        break

                                summaries.append(
                                    {
                                        "page": i,
                                        "text": summary_text[:min_pos].strip(),
                                        "language": summary_word,
                                    }
                                )
                                break

            return summaries


class AuthorizationExtractor(PDFExtractorBase):
    """Clase para extraer datos de formularios de autorización."""

    def extract_data(self) -> Dict[str, Union[str, List[str], Dict]]:
        """Extrae datos del formulario de autorización."""
        try:
            with pdfplumber.open(self.pdf_file) as pdf:
                # Extraer datos de autores
                person_extractor = PersonDataExtractor()
                first_page = self.clean_text(pdf.pages[0].extract_text())
                last_page = self.clean_text(pdf.pages[-1].extract_text())

                # Buscar DNIs primero en la última página
                dnis = person_extractor.extract_dni(last_page)

                # Si no se encuentran DNIs en la última página, buscar en la primera
                if not dnis:
                    dnis = person_extractor.extract_dni(first_page)

                author_data = {
                    "names": person_extractor.extract_full_name(first_page),
                    "dnis": dnis,
                    "phones": person_extractor.extract_phone(first_page),
                    "emails": person_extractor.extract_email(first_page),
                }

                # Extraer datos de asesores y jurado
                second_page = self.clean_text(pdf.pages[1].extract_text())
                advisor_data = self.extract_advisors(second_page)
                jury_data = self.extract_jury(second_page)

                # Extraer datos de conformidad
                last_page = self.clean_text(pdf.pages[-1].extract_text())
                conformity_data = self.extract_conformity(last_page)

                # Construir resultado estandarizado
                self.extracted_data = {
                    "title": conformity_data.get("title"),
                    "year": conformity_data.get("year"),
                    "faculty": None,
                    "work_type": None,
                    "authors": [
                        {"id": author["id"], "full_name": author["full_name"]}
                        for author in author_data.get("authors", [])
                    ],
                    "advisors": advisor_data,
                    "jury": jury_data,
                    "abstracts": [],
                    "new_values": {
                        "faculty": None,
                        "work_type": None,
                        "authors": [
                            name
                            for name in author_data["names"]
                            if not any(
                                a["full_name"] == name
                                for a in author_data.get("authors", [])
                            )
                        ],
                        "advisors": [],
                        "jury": [],
                    },
                }

                return {"status": "success", "data": self.extracted_data}

        except Exception as e:
            import traceback

            traceback.print_exc()
            return {
                "status": "error",
                "message": "Error al procesar el formulario de autorización",
                "error": str(e),
            }

    def extract_advisors(self, text: str) -> List[Dict[str, str]]:
        """Extrae información de los asesores."""
        advisor_data = []
        advisor_sections = re.finditer(
            r"ASESOR \d+:(.*?)(?=(?:ASESOR \d+:|JURADO|$))", text, re.DOTALL
        )

        for i, section in enumerate(advisor_sections):
            advisor_text = section.group(1).strip()
            print("Advisor text:", advisor_text)
            patterns = (
                ADVISOR_PATTERNS["first_advisor"]
                if i == 0
                else ADVISOR_PATTERNS["other_advisors"]
            )

            advisor = {
                field: self.extract_field(advisor_text, pattern)
                for field, pattern in patterns.items()
            }

            # Limpiar datos
            if advisor["phone"]:
                advisor["phone"] = re.sub(r"\s+", "", advisor["phone"])
            if advisor["orcid"]:
                advisor["orcid"] = re.sub(r"\s+", "", advisor["orcid"])
            if advisor["email"]:
                advisor["email"] = re.sub(r"\s+", "", advisor["email"])

            if any(advisor.values()):
                advisor_obj = Asesor().get_by_dni(advisor["dni"])
                if advisor_obj:
                    advisor_data.append(
                        {"id": advisor_obj.id, "full_name": advisor_obj.full_name}
                    )

        return advisor_data

    def _split_full_name(self, full_name: str) -> Tuple[str, str]:
        """Separa el nombre completo en nombres y apellidos.

        Args:
            full_name: Nombre completo en formato 'APELLIDOS, NOMBRES'

        Returns:
            Tuple con (first_name, last_name)
        """
        parts = full_name.split(",", 1)
        if len(parts) == 2:
            last_name = parts[0].strip()
            first_name = parts[1].strip()
        else:
            # Si no hay coma, asumimos que el último espacio separa nombres y apellidos
            parts = full_name.rsplit(" ", 1)
            if len(parts) == 2:
                first_name = parts[1].strip()
                last_name = parts[0].strip()
            else:
                first_name = full_name
                last_name = ""
        return first_name, last_name

    def extract_jury(self, text: str) -> List[Dict[str, str]]:
        """Extrae información del jurado."""
        jury_data = []
        jury_sections = re.finditer(
            r"JURADO \d+:(.*?)(?=(?:JURADO \d+:|$))", text, re.DOTALL
        )

        for section in jury_sections:
            jury_text = section.group(1).strip()
            print("Jury text:", jury_text)

            # Buscar nombre con múltiples patrones
            name = None
            for pattern in JURY_PATTERNS["name"]:
                name_match = re.search(pattern, jury_text)
                if name_match:
                    name = name_match.group(1).strip()
                    break

            # Buscar DNI con múltiples patrones
            dni = None
            for pattern in JURY_PATTERNS["dni"]:
                dni_match = re.search(pattern, jury_text)
                if dni_match:
                    dni = dni_match.group(1).strip()
                    break

            if name and dni:
                # Separar nombres y apellidos
                first_name, last_name = self._split_full_name(name)

                # Buscar o crear el jurado
                jury_obj = Jurado.get_by_dni(dni)
                if not jury_obj:
                    jury_obj = Jurado.objects.create(
                        nombres=first_name, apellidos=last_name, dni=dni
                    )

                jury_data.append(
                    {"id": jury_obj.id, "full_name": jury_obj.full_name})

        return jury_data

    def extract_conformity(self, text: str) -> Dict[str, str]:
        """Extrae datos de la página de conformidad."""
        try:
            # Extraer título completo
            title_parts = []

            first_part = re.search(
                r"CONFORMIDAD.*?([A-Z\s]+)(?=Título de la obra:)", text, re.DOTALL
            )
            if first_part:
                title_parts.append(first_part.group(1).strip())

            second_part = re.search(
                r"Título de la obra:\s*(.*?)(?=\s*[A-Z\s]+Autor)", text, re.DOTALL
            )
            if second_part:
                title_parts.append(second_part.group(1).strip())

            # Combinar partes y limpiar
            title = " ".join(title_parts).strip()
            title = re.sub(r"\s+", " ", title)

            # Extraer fecha
            date_match = re.search(r"Fecha:[\s]*(\d{2}/\d{2}/\d{4})", text)
            year = date_match.group(1).split("/")[-1] if date_match else None

            return {"title": title, "year": year}

        except Exception as e:
            return {
                "status": "error",
                "message": "Error extracting conformity data",
                "error": str(e),
            }


def create_pdf_extractor(pdf_file, document_type: str) -> PDFExtractorBase:
    """
    Factory para crear el extractor apropiado según el tipo de documento.

    Args:
        pdf_file: Archivo PDF (puede ser una ruta str o un UploadedFile de Django)
        document_type (str): Tipo de documento ('thesis' o 'authorization')

    Returns:
        PDFExtractorBase: Instancia del extractor apropiado
    """
    extractors = {"thesis": ThesisExtractor,
                  "authorization": AuthorizationExtractor}

    extractor_class = extractors.get(document_type)
    if not extractor_class:
        raise ValueError(f"Tipo de documento no soportado: {document_type}")

    return extractor_class(pdf_file)

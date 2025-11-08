#!/usr/bin/env python
"""
Script de entrenamiento para mejorar los patrones regex de extracción de facultad.

Este script permite:
- Probar diferentes patrones regex en PDFs de tesis
- Ver los resultados de extracción
- Comparar con las facultades existentes en la base de datos
- Guardar ejemplos exitosos y fallidos
- Iterar y mejorar los patrones

Uso:
    python scripts/train_faculty_regex.py [ruta_al_pdf]
    python scripts/train_faculty_regex.py --interactive
    python scripts/train_faculty_regex.py --test-patterns
"""

import pdfplumber
from gestion_tesis.models import Facultad
from gestion_tesis.utils.regex_patterns import THESIS_PATTERNS
import django
import os
import sys
import re
import json
from pathlib import Path
from typing import List, Dict, Optional

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Configurar Django ANTES de importar módulos de Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'repositorio_tesis.settings')
django.setup()

# Ahora podemos importar módulos de Django


class FacultyRegexTrainer:
    """Clase para entrenar y mejorar patrones regex de extracción de facultad."""

    def __init__(self):
        self.current_pattern = THESIS_PATTERNS.get("faculty", "")
        self.test_results = []
        self.examples_dir = Path(__file__).parent.parent / \
            "scripts" / "regex_training"
        self.examples_dir.mkdir(exist_ok=True)
        self.tesis_dir = Path(__file__).parent / "tesis"

    def clean_text(self, text: str) -> str:
        """Limpia el texto extraído del PDF."""
        if not text:
            return ""
        return re.sub(r"\s+", " ", text).strip().replace("_", "")

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extrae el texto de la primera página del PDF."""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                if len(pdf.pages) > 0:
                    first_page_text = pdf.pages[0].extract_text()
                    return self.clean_text(first_page_text) if first_page_text else ""
        except FileNotFoundError as e:
            print(f"Error: Archivo no encontrado: {e}")
        except Exception as e:  # pylint: disable=broad-except
            print(f"Error al leer PDF: {e}")
        return ""

    def extract_field(self, text: str, pattern: str) -> Optional[str]:
        """Extrae un campo usando un patrón regex."""
        try:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                value = match.group(1).strip()
                value = value.strip("- ")
                value = re.sub(r'[_\s"\u201C\u201D\u0022]+',
                               " ", value).strip()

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
                    value = re.sub(word_pattern, '', value,
                                   flags=re.IGNORECASE)

                # Normalizar espacios múltiples
                value = re.sub(r'\s+', ' ', value).strip()

                return value if value else None
        except re.error as e:
            print(f"Error en patrón regex: {e}")
        return None

    def test_pattern(self, text: str, pattern: str) -> Dict:
        """Prueba un patrón regex en un texto y retorna los resultados."""
        result = {
            "pattern": pattern,
            "extracted": None,
            "matches": [],
            "all_matches": [],
            "error": None
        }

        try:
            # Buscar todas las coincidencias
            matches = list(re.finditer(pattern, text, re.IGNORECASE))
            result["all_matches"] = [
                {
                    "match": m.group(0),
                    "captured": m.group(1) if m.groups() else None,
                    "start": m.start(),
                    "end": m.end()
                }
                for m in matches
            ]

            # Extraer el valor usando el método estándar
            extracted = self.extract_field(text, pattern)
            result["extracted"] = extracted

            # Verificar si coincide con alguna facultad
            if extracted:
                result["matches"] = self.find_matching_faculties(extracted)

        except re.error as e:
            result["error"] = str(e)

        return result

    def find_matching_faculties(self, extracted_name: str) -> List[Dict]:
        """Encuentra facultades que coinciden con el nombre extraído."""
        matches = []
        normalized_search = Facultad.normalize_text(extracted_name)

        for facultad in Facultad.objects.all():  # pylint: disable=no-member
            normalized_facultad = Facultad.normalize_text(facultad.nombre)

            # Coincidencia exacta
            if normalized_facultad == normalized_search:
                matches.append({
                    "facultad": facultad.nombre,
                    "match_type": "exacta",
                    "score": 100
                })
            # Coincidencia parcial (el nombre extraído contiene el nombre de la facultad)
            elif normalized_search in normalized_facultad or normalized_facultad in normalized_search:
                score = (len(normalized_search) /
                         len(normalized_facultad)) * 100
                matches.append({
                    "facultad": facultad.nombre,
                    "match_type": "parcial",
                    "score": round(score, 2)
                })

        # Ordenar por score descendente
        matches.sort(key=lambda x: x["score"], reverse=True)
        return matches

    def show_text_context(self, text: str, pattern: str, context_lines: int = 3):
        """Muestra el contexto alrededor de las coincidencias del patrón."""
        print("\n" + "="*80)
        print("CONTEXTO DEL TEXTO EXTRAÍDO:")
        print("="*80)

        # Buscar todas las coincidencias
        matches = list(re.finditer(pattern, text, re.IGNORECASE))

        if not matches:
            print("No se encontraron coincidencias con el patrón.")
            # Mostrar líneas que contienen "FACULTAD"
            lines = text.split('\n')
            for i, line in enumerate(lines):
                if 'FACULTAD' in line.upper():
                    start = max(0, i - context_lines)
                    end = min(len(lines), i + context_lines + 1)
                    print(f"\nLínea {i+1} (contexto):")
                    for j in range(start, end):
                        marker = ">>> " if j == i else "    "
                        print(f"{marker}{j+1:4d}: {lines[j]}")
        else:
            for idx, match in enumerate(matches, 1):
                print(f"\nCoincidencia {idx}:")
                print(f"  Texto completo: {match.group(0)}")
                if match.groups():
                    print(f"  Capturado: {match.group(1)}")
                print(f"  Posición: {match.start()}-{match.end()}")

                # Mostrar contexto
                start = max(0, match.start() - 200)
                end = min(len(text), match.end() + 200)
                context = text[start:end]
                print("\n  Contexto:")
                print(f"  {context[:100]}...{context[-100:]}")

        print("="*80)

    def interactive_test(self, pdf_path: Optional[str] = None):
        """Modo interactivo para probar patrones."""
        print("\n" + "="*80)
        print("ENTRENADOR DE PATRONES REGEX PARA EXTRACCIÓN DE FACULTAD")
        print("="*80)

        # Cargar texto del PDF
        if pdf_path and os.path.exists(pdf_path):
            print(f"\nCargando PDF: {pdf_path}")
            text = self.extract_text_from_pdf(pdf_path)
        else:
            # Solicitar ruta del PDF
            pdf_path = input(
                "\nIngrese la ruta al PDF de tesis (o Enter para usar texto manual): ").strip()
            if pdf_path and os.path.exists(pdf_path):
                text = self.extract_text_from_pdf(pdf_path)
            else:
                print("\nModo manual: Ingrese el texto de la primera página del PDF")
                print("(Puede pegar múltiples líneas, termine con una línea vacía):")
                lines = []
                while True:
                    line = input()
                    if not line:
                        break
                    lines.append(line)
                text = self.clean_text("\n".join(lines))

        if not text:
            print("Error: No se pudo extraer texto del PDF.")
            return

        print(f"\nTexto extraído ({len(text)} caracteres):")
        print("-" * 80)
        # Mostrar primeras 500 caracteres
        print(text[:500] + ("..." if len(text) > 500 else ""))
        print("-" * 80)

        # Mostrar facultades disponibles
        print("\nFacultades disponibles en la base de datos:")
        facultades = list(Facultad.objects.all().values_list(  # pylint: disable=no-member
            'nombre', flat=True))
        for i, fac in enumerate(facultades, 1):
            print(f"  {i}. {fac}")

        # Patrón actual
        print(f"\nPatrón actual: {self.current_pattern}")

        # Probar patrón actual
        print("\n" + "="*80)
        print("PROBANDO PATRÓN ACTUAL")
        print("="*80)
        result = self.test_pattern(text, self.current_pattern)
        self.print_result(result)
        self.show_text_context(text, self.current_pattern)

        # Bucle interactivo
        while True:
            print("\n" + "="*80)
            print("OPCIONES:")
            print("  1. Probar nuevo patrón")
            print("  2. Ver contexto del texto")
            print("  3. Probar múltiples patrones")
            print("  4. Guardar resultado")
            print("  5. Salir")
            print("="*80)

            choice = input("\nSeleccione una opción: ").strip()

            if choice == "1":
                new_pattern = input(
                    "\nIngrese el nuevo patrón regex: ").strip()
                if new_pattern:
                    print(f"\nProbando patrón: {new_pattern}")
                    result = self.test_pattern(text, new_pattern)
                    self.print_result(result)
                    self.show_text_context(text, new_pattern)

                    save = input(
                        "\n¿Desea guardar este resultado? (s/n): ").strip().lower()
                    if save == 's':
                        self.save_result(pdf_path, text, new_pattern, result)

            elif choice == "2":
                pattern = input(
                    "\nIngrese el patrón regex a analizar: ").strip()
                if pattern:
                    self.show_text_context(text, pattern)

            elif choice == "3":
                self.test_multiple_patterns(text)

            elif choice == "4":
                pattern = input("\nIngrese el patrón a guardar: ").strip(
                ) or self.current_pattern
                self.save_result(pdf_path, text, pattern, result)

            elif choice == "5":
                break

            else:
                print("Opción no válida.")

    def test_multiple_patterns(self, text: str):
        """Prueba múltiples patrones sugeridos."""
        print("\n" + "="*80)
        print("PROBANDO MÚLTIPLES PATRONES SUGERIDOS")
        print("="*80)

        # Patrones sugeridos basados en variaciones comunes
        suggested_patterns = [
            self.current_pattern,
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA))",
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA|UNIVERSITARIA))",
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA|UNIVERSITARIA|DE))",
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA|UNIVERSITARIA|DE|Y))",
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?=\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA|UNIVERSITARIA|DE|Y|$))",
            r"(?:^|\n)\s*FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL))",
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA|UNIVERSITARIA|DE|Y|$))",
        ]

        results = []
        for i, pattern in enumerate(suggested_patterns, 1):
            print(
                f"\n[{i}/{len(suggested_patterns)}] Probando patrón {i}: {pattern}")
            result = self.test_pattern(text, pattern)
            results.append(result)
            self.print_result(result, compact=True)

        # Mostrar resumen
        print("\n" + "="*80)
        print("RESUMEN DE RESULTADOS")
        print("="*80)
        for i, result in enumerate(results, 1):
            status = "✓" if result.get("matches") and result["matches"][0].get(
                "match_type") == "exacta" else "✗"
            extracted = result.get("extracted", "N/A")
            match_info = ""
            if result.get("matches"):
                best_match = result["matches"][0]
                match_info = f" → {best_match['facultad']} ({best_match['match_type']})"
            print(f"{status} Patrón {i}: {extracted}{match_info}")

    def print_result(self, result: Dict, compact: bool = False):
        """Imprime los resultados de una prueba."""
        if compact:
            extracted = result.get("extracted", "N/A")
            matches = result.get("matches", [])
            if matches:
                best = matches[0]
                print(
                    f"  Extraído: {extracted} → {best['facultad']} ({best['match_type']})")
            else:
                print(f"  Extraído: {extracted} (sin coincidencias)")
            return

        print(f"\nPatrón: {result['pattern']}")

        if result.get("error"):
            print(f"ERROR: {result['error']}")
            return

        extracted = result.get("extracted")
        if extracted:
            print(f"Valor extraído: '{extracted}'")
        else:
            print("No se extrajo ningún valor")

        matches = result.get("matches", [])
        if matches:
            print(f"\nCoincidencias encontradas ({len(matches)}):")
            for match in matches[:5]:  # Mostrar solo las 5 mejores
                print(
                    f"  - {match['facultad']} ({match['match_type']}, score: {match['score']})")
        else:
            print(
                "\nNo se encontraron coincidencias con las facultades de la base de datos")

        all_matches = result.get("all_matches", [])
        if all_matches:
            print(f"\nTotal de coincidencias en el texto: {len(all_matches)}")
            # Mostrar solo las primeras 3
            for i, match in enumerate(all_matches[:3], 1):
                print(
                    f"  {i}. '{match['captured']}' (posición {match['start']}-{match['end']})")

    def save_result(self, pdf_path: str, text: str, pattern: str, result: Dict):
        """Guarda un resultado de prueba para análisis posterior."""
        filename = f"result_{len(self.test_results) + 1}.json"
        filepath = self.examples_dir / filename

        data = {
            "pdf_path": pdf_path,
            "pattern": pattern,
            # Guardar solo los primeros 1000 caracteres
            "text_preview": text[:1000],
            "result": {
                "extracted": result.get("extracted"),
                "matches": result.get("matches", []),
                "all_matches_count": len(result.get("all_matches", [])),
                "error": result.get("error")
            },
            "timestamp": str(Path(pdf_path).stat().st_mtime) if pdf_path and os.path.exists(pdf_path) else None
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"\nResultado guardado en: {filepath}")
        self.test_results.append(data)

    def get_pdf_files(self, directory: Optional[Path] = None) -> List[Path]:
        """Obtiene todos los archivos PDF de un directorio."""
        if directory is None:
            directory = self.tesis_dir

        if not directory.exists():
            return []

        pdf_files = list(directory.glob("*.pdf"))
        return sorted(pdf_files)

    def batch_test_patterns(self, patterns: Optional[List[str]] = None):
        """Prueba múltiples patrones en todos los PDFs de scripts/tesis/."""
        pdf_files = self.get_pdf_files()

        if not pdf_files:
            print(f"No se encontraron PDFs en {self.tesis_dir}")
            return

        if patterns is None:
            patterns = self.get_suggested_patterns()

        print("\n" + "="*80)
        print("PROCESAMIENTO EN BATCH DE TODOS LOS PDFs")
        print("="*80)
        print(f"PDFs encontrados: {len(pdf_files)}")
        print(f"Patrones a probar: {len(patterns)}")
        print("="*80)

        # Estructura para almacenar resultados
        results_by_pattern = {pattern: [] for pattern in patterns}
        results_by_pdf = {}

        # Procesar cada PDF
        for idx, pdf_path in enumerate(pdf_files, 1):
            print(f"\n[{idx}/{len(pdf_files)}] Procesando: {pdf_path.name}")
            text = self.extract_text_from_pdf(str(pdf_path))

            if not text:
                print("  ⚠ No se pudo extraer texto")
                continue

            pdf_results = {
                "pdf_name": pdf_path.name,
                "pdf_path": str(pdf_path),
                "patterns": {}
            }

            # Probar cada patrón
            for pattern in patterns:
                result = self.test_pattern(text, pattern)
                results_by_pattern[pattern].append({
                    "pdf_name": pdf_path.name,
                    "result": result
                })
                pdf_results["patterns"][pattern] = result

            results_by_pdf[pdf_path.name] = pdf_results

        # Generar estadísticas
        self.print_batch_statistics(results_by_pattern, results_by_pdf)

        # Guardar resultados
        self.save_batch_results(results_by_pattern, results_by_pdf)

        return results_by_pattern, results_by_pdf

    def get_suggested_patterns(self) -> List[str]:
        """Obtiene la lista de patrones sugeridos."""
        return [
            self.current_pattern,
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL))",
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA))",
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA|UNIVERSITARIA))",
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA|UNIVERSITARIA|DE))",
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA|UNIVERSITARIA|DE|Y))",
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?=\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA|UNIVERSITARIA|DE|Y|$))",
            r"(?:^|\n)\s*FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL))",
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA|UNIVERSITARIA|DE|Y|$))",
            # Patrones adicionales más flexibles
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?=\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA|UNIVERSITARIA|DE|Y|\n|$))",
            r"FACULTAD\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s+(?:ESCUELA|MAESTRÍA|DOCTORADO|PROFESIONAL|ACADÉMICA|UNIVERSITARIA|DE|Y|$|\n))",
        ]

    def print_batch_statistics(self, results_by_pattern: Dict, results_by_pdf: Dict):
        """Imprime estadísticas del procesamiento en batch."""
        print("\n" + "="*80)
        print("ESTADÍSTICAS POR PATRÓN")
        print("="*80)

        pattern_stats = []

        for pattern, results in results_by_pattern.items():
            total = len(results)
            if total == 0:
                continue

            exact_matches = 0
            partial_matches = 0
            no_matches = 0
            no_extraction = 0

            extracted_values = []

            for item in results:
                result = item["result"]
                extracted = result.get("extracted")

                if not extracted:
                    no_extraction += 1
                    continue

                extracted_values.append(extracted)
                matches = result.get("matches", [])

                if matches:
                    if matches[0].get("match_type") == "exacta":
                        exact_matches += 1
                    else:
                        partial_matches += 1
                else:
                    no_matches += 1

            success_rate = (exact_matches / total * 100) if total > 0 else 0

            pattern_stats.append({
                "pattern": pattern,
                "total": total,
                "exact_matches": exact_matches,
                "partial_matches": partial_matches,
                "no_matches": no_matches,
                "no_extraction": no_extraction,
                "success_rate": success_rate,
                "extracted_values": extracted_values
            })

        # Ordenar por tasa de éxito
        pattern_stats.sort(key=lambda x: x["success_rate"], reverse=True)

        # Mostrar estadísticas
        for stat in pattern_stats:
            print(f"\nPatrón: {stat['pattern'][:80]}...")
            print(f"  Total procesados: {stat['total']}")
            print(
                f"  ✓ Coincidencias exactas: {stat['exact_matches']} ({stat['exact_matches']/stat['total']*100:.1f}%)")
            print(
                f"  ~ Coincidencias parciales: {stat['partial_matches']} ({stat['partial_matches']/stat['total']*100:.1f}%)")
            print(
                f"  ✗ Sin coincidencias: {stat['no_matches']} ({stat['no_matches']/stat['total']*100:.1f}%)")
            print(
                f"  ⚠ Sin extracción: {stat['no_extraction']} ({stat['no_extraction']/stat['total']*100:.1f}%)")
            print(f"  Tasa de éxito: {stat['success_rate']:.1f}%")

            # Mostrar valores únicos extraídos
            unique_values = list(set(stat['extracted_values']))
            if unique_values:
                print(f"  Valores extraídos únicos ({len(unique_values)}):")
                for val in unique_values[:5]:
                    print(f"    - {val}")
                if len(unique_values) > 5:
                    print(f"    ... y {len(unique_values) - 5} más")

        # Resumen por PDF
        print("\n" + "="*80)
        print("RESUMEN POR PDF")
        print("="*80)

        for pdf_name, pdf_data in results_by_pdf.items():
            print(f"\n{pdf_name}:")
            best_pattern = None
            best_result = None

            for pattern, result in pdf_data["patterns"].items():
                matches = result.get("matches", [])
                if matches and matches[0].get("match_type") == "exacta":
                    if best_result is None or matches[0].get("score", 0) > best_result.get("score", 0):
                        best_pattern = pattern
                        best_result = matches[0]

            if best_pattern:
                extracted = pdf_data["patterns"][best_pattern].get("extracted")
                print(
                    f"  ✓ Mejor resultado: '{extracted}' → {best_result['facultad']}")
                print(f"    Patrón: {best_pattern[:60]}...")
            else:
                # Buscar el mejor resultado parcial
                for pattern, result in pdf_data["patterns"].items():
                    matches = result.get("matches", [])
                    if matches:
                        if best_result is None or matches[0].get("score", 0) > best_result.get("score", 0):
                            best_pattern = pattern
                            best_result = matches[0]

                if best_pattern:
                    extracted = pdf_data["patterns"][best_pattern].get(
                        "extracted")
                    print(
                        f"  ~ Mejor resultado parcial: '{extracted}' → {best_result['facultad']} (score: {best_result['score']})")
                else:
                    print("  ✗ No se encontraron coincidencias")
                    # Mostrar qué se extrajo
                    for pattern, result in pdf_data["patterns"].items():
                        extracted = result.get("extracted")
                        if extracted:
                            print(
                                f"    Extraído con patrón actual: '{extracted}'")
                            break

    def save_batch_results(self, results_by_pattern: Dict, results_by_pdf: Dict):
        """Guarda los resultados del procesamiento en batch."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        batch_file = self.examples_dir / f"batch_results_{timestamp}.json"

        data = {
            "timestamp": str(Path(__file__).stat().st_mtime),
            "total_pdfs": len(results_by_pdf),
            "patterns_tested": list(results_by_pattern.keys()),
            "results_by_pattern": {},
            "results_by_pdf": {}
        }

        # Simplificar resultados para guardar
        for pattern, results in results_by_pattern.items():
            data["results_by_pattern"][pattern] = [
                {
                    "pdf_name": item["pdf_name"],
                    "extracted": item["result"].get("extracted"),
                    "has_exact_match": bool(
                        item["result"].get("matches") and
                        item["result"]["matches"][0].get(
                            "match_type") == "exacta"
                    ),
                    "best_match": item["result"]["matches"][0] if item["result"].get("matches") else None
                }
                for item in results
            ]

        for pdf_name, pdf_data in results_by_pdf.items():
            data["results_by_pdf"][pdf_name] = {
                "pdf_path": pdf_data["pdf_path"],
                "best_pattern": None,
                "best_result": None
            }

            # Encontrar el mejor resultado
            for pattern, result in pdf_data["patterns"].items():
                matches = result.get("matches", [])
                if matches and matches[0].get("match_type") == "exacta":
                    data["results_by_pdf"][pdf_name]["best_pattern"] = pattern
                    data["results_by_pdf"][pdf_name]["best_result"] = {
                        "extracted": result.get("extracted"),
                        "facultad": matches[0]["facultad"],
                        "match_type": matches[0]["match_type"]
                    }
                    break

        with open(batch_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"\n✓ Resultados guardados en: {batch_file}")

    def analyze_saved_results(self):
        """Analiza los resultados guardados para encontrar patrones comunes."""
        results_files = list(self.examples_dir.glob("result_*.json"))
        batch_files = list(self.examples_dir.glob("batch_results_*.json"))

        if not results_files and not batch_files:
            print("No hay resultados guardados para analizar.")
            return

        if batch_files:
            print(
                f"\nAnalizando {len(batch_files)} archivos de resultados en batch...")
            latest_batch = max(batch_files, key=lambda p: p.stat().st_mtime)

            with open(latest_batch, 'r', encoding='utf-8') as f:
                batch_data = json.load(f)

            print(f"\nArchivo: {latest_batch.name}")
            print(f"PDFs procesados: {batch_data.get('total_pdfs', 0)}")
            print(
                f"Patrones probados: {len(batch_data.get('patterns_tested', []))}")

            # Analizar por patrón
            print("\n" + "="*80)
            print("ANÁLISIS POR PATRÓN")
            print("="*80)

            for pattern, results in batch_data.get("results_by_pattern", {}).items():
                total = len(results)
                exact = sum(1 for r in results if r.get("has_exact_match"))
                success_rate = (exact / total * 100) if total > 0 else 0

                print(f"\n{pattern[:60]}...")
                print(
                    f"  Tasa de éxito: {success_rate:.1f}% ({exact}/{total})")

        # Análisis de resultados individuales
        if results_files:
            print(
                f"\nAnalizando {len(results_files)} resultados individuales...")

            successful = []
            failed = []

            for filepath in results_files:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    result = data.get("result", {})

                    if result.get("matches") and result["matches"][0].get("match_type") == "exacta":
                        successful.append(data)
                    else:
                        failed.append(data)

            print(f"\nExitosos: {len(successful)}")
            print(f"Fallidos: {len(failed)}")

            if failed:
                print("\nCasos fallidos:")
                for case in failed[:5]:
                    print(f"  - Extraído: '{case['result'].get('extracted')}'")
                    print(f"    Patrón: {case['pattern']}")


def main():
    """Función principal."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Entrenador de patrones regex para extracción de facultad')
    parser.add_argument('pdf_path', nargs='?',
                        help='Ruta al PDF de tesis a analizar')
    parser.add_argument('--interactive', '-i',
                        action='store_true', help='Modo interactivo')
    parser.add_argument('--test-patterns', '-t', action='store_true',
                        help='Probar múltiples patrones sugeridos')
    parser.add_argument('--analyze', '-a', action='store_true',
                        help='Analizar resultados guardados')
    parser.add_argument('--batch', '-b', action='store_true',
                        help='Procesar todos los PDFs de scripts/tesis/ en batch')
    parser.add_argument('--patterns', '-p', nargs='+',
                        help='Lista de patrones regex a probar (solo con --batch)')

    args = parser.parse_args()

    trainer = FacultyRegexTrainer()

    if args.batch:
        patterns = args.patterns if args.patterns else None
        trainer.batch_test_patterns(patterns)
    elif args.analyze:
        trainer.analyze_saved_results()
    elif args.interactive or args.pdf_path or args.test_patterns:
        trainer.interactive_test(args.pdf_path)
    else:
        print(__doc__)
        print("\nOpciones disponibles:")
        print("  --batch, -b     : Procesar todos los PDFs de scripts/tesis/")
        print("  --interactive, -i: Modo interactivo")
        print("  --analyze, -a   : Analizar resultados guardados")
        print("\nEjemplo: python scripts/train_faculty_regex.py --batch")


if __name__ == "__main__":
    main()

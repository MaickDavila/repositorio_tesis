#!/usr/bin/env python
"""
Script para cargar datos iniciales de prueba en la base de datos.
Ejecutar desde la raíz del proyecto con: python data_load.py
"""
import os
import sys
import django
import random

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'repositorio_tesis.settings')
django.setup()

# Importar modelos después de configurar Django
from gestion_tesis.models import (
    Autor, Asesor, Jurado, Carrera, Facultad, 
    Grado, Nivel, TipoTesis, Disciplina, Tesis, Resumen
)

def crear_registros(modelo, lista_datos):
    """
    Función para crear registros de un modelo dado.
    Recibe un modelo de Django y una lista de diccionarios con los datos.
    Retorna una lista de objetos creados.
    """
    objetos = []
    for i, datos in enumerate(lista_datos):
        try:
            obj = modelo.objects.create(**datos)
            objetos.append(obj)
            print(f"  - Creado {modelo.__name__}: {obj}")
        except Exception as e:
            print(f"  - Error al crear {modelo.__name__} {i+1}: {e}")
    return objetos

def limpiar_datos():
    """Función para eliminar todos los datos existentes en los modelos"""
    print("Limpiando datos de los modelos...")
    
    # Orden de eliminación basado en dependencias (primero los que dependen de otros)
    # Eliminar modelos con relaciones a otros modelos primero
    print("  - Eliminando datos de Tesis...")
    Tesis.objects.all().delete()
    
    print("  - Eliminando datos de Resumen...")
    Resumen.objects.all().delete()
    
    print("  - Eliminando datos de Disciplina...")
    Disciplina.objects.all().delete()
    
    print("  - Eliminando datos de Carrera...")
    Carrera.objects.all().delete()
    
    # Ahora eliminar modelos base
    print("  - Eliminando datos de Autor...")
    Autor.objects.all().delete()
    
    print("  - Eliminando datos de Asesor...")
    Asesor.objects.all().delete()
    
    print("  - Eliminando datos de Jurado...")
    Jurado.objects.all().delete()
    
    print("  - Eliminando datos de Facultad...")
    Facultad.objects.all().delete()
    
    print("  - Eliminando datos de Grado...")
    Grado.objects.all().delete()
    
    print("  - Eliminando datos de Nivel...")
    Nivel.objects.all().delete()
    
    print("  - Eliminando datos de TipoTesis...")
    TipoTesis.objects.all().delete()
    
    print("Datos eliminados exitosamente.")

def main():
    """Función principal para cargar datos iniciales"""
    print("Iniciando carga de datos iniciales...")
    
    # Primero limpiar todos los datos existentes
    limpiar_datos()
    
    # Crear Facultades (basadas en la UNAP)
    facultades = [
        {"nombre": "Facultad de Ingeniería"},
        {"nombre": "Facultad de Medicina Humana"},
        {"nombre": "Facultad de Enfermería"},
        {"nombre": "Facultad de Odontología"},
        {"nombre": "Facultad de Ciencias Biológicas"},
        {"nombre": "Facultad de Ciencias de la Educación y Humanidades"},
        {"nombre": "Facultad de Ciencias Económicas y de Negocios"},
        {"nombre": "Facultad de Farmacia y Bioquímica"},
        {"nombre": "Facultad de Derecho y Ciencias Políticas"},
        {"nombre": "Facultad de Agronomía"},
    ]
    
    # Crear Grados 
    grados = [
        {"nombre": "Bachiller"},
        {"nombre": "Maestro"},
        {"nombre": "Doctor"},
        {"nombre": "Licenciado"},
        {"nombre": "Especialista"},
        {"nombre": "Técnico"},
        {"nombre": "Profesional"},
        {"nombre": "Diplomado"},
        {"nombre": "MBA"},
        {"nombre": "Postdoctorado"},
    ]

    # Crear Niveles
    niveles = [
        {"nombre": "Pregrado"},
        {"nombre": "Postgrado"},
        {"nombre": "Doctorado"},
        {"nombre": "Maestría"},
        {"nombre": "Especialización"},
        {"nombre": "Técnico Superior"},
        {"nombre": "Técnico Medio"},
        {"nombre": "Diplomado"},
        {"nombre": "Curso de Extensión"},
        {"nombre": "Certificación Profesional"},
    ]
    
    # Crear Tipos de Tesis
    tipos_tesis = [
        {"nombre": "Investigación Aplicada"},
        {"nombre": "Investigación Básica"},
        {"nombre": "Tesis Doctoral"},
        {"nombre": "Monografía"},
        {"nombre": "Proyecto de Investigación"},
        {"nombre": "Estudio de Caso"},
        {"nombre": "Investigación Experimental"},
        {"nombre": "Investigación Descriptiva"},
        {"nombre": "Investigación Correlacional"},
        {"nombre": "Investigación Exploratoria"},
    ]
    
    # Crear Autores
    autores = [
        {"nombres": "Juan Carlos", "apellidos": "Pérez García", "dni": "12345678"},
        {"nombres": "María Elena", "apellidos": "Rodríguez López", "dni": "87654321"},
        {"nombres": "Pedro Antonio", "apellidos": "Gómez Torres", "dni": "23456789"},
        {"nombres": "Ana Lucía", "apellidos": "Martínez Ríos", "dni": "34567890"},
        {"nombres": "Carlos Alberto", "apellidos": "Sánchez Vega", "dni": "45678901"},
        {"nombres": "Lucía Fernanda", "apellidos": "Díaz Mendoza", "dni": "56789012"},
        {"nombres": "José Miguel", "apellidos": "Torres Castro", "dni": "67890123"},
        {"nombres": "Sofía Alejandra", "apellidos": "Vargas Montero", "dni": "78901234"},
        {"nombres": "Roberto Javier", "apellidos": "Morales Osorio", "dni": "89012345"},
        {"nombres": "Laura Patricia", "apellidos": "Quispe Flores", "dni": "90123456"},
    ]
    
    # Crear Asesores
    asesores = [
        {"nombres": "Luis Alberto", "apellidos": "Sánchez Mendoza", "dni": "34567891", "orcid": "0000-0002-1234-5678"},
        {"nombres": "Ana María", "apellidos": "Fernández Castro", "dni": "45678912", "orcid": "0000-0002-3456-7890"},
        {"nombres": "Jorge Eduardo", "apellidos": "Ramírez Prado", "dni": "56789123", "orcid": "0000-0003-4567-8901"},
        {"nombres": "Claudia Beatriz", "apellidos": "Ortiz Medina", "dni": "67891234", "orcid": "0000-0003-5678-9012"},
        {"nombres": "Ricardo Antonio", "apellidos": "Valenzuela Rojas", "dni": "78912345", "orcid": "0000-0001-6789-0123"},
        {"nombres": "Patricia Elena", "apellidos": "Luna Miranda", "dni": "89123456", "orcid": ""},
        {"nombres": "Fernando José", "apellidos": "Huamán Chávez", "dni": "91234567", "orcid": "0000-0004-7890-1234"},
        {"nombres": "Mónica Alessandra", "apellidos": "Paredes Núñez", "dni": "01234568", "orcid": "0000-0004-8901-2345"},
        {"nombres": "César Augusto", "apellidos": "Benites Rivas", "dni": "12345690", "orcid": ""},
        {"nombres": "Verónica Isabel", "apellidos": "Castillo Zegarra", "dni": "23456701", "orcid": "0000-0001-9012-3456"},
    ]
    
    # Crear Jurados
    jurados = [
        {"nombres": "Roberto José", "apellidos": "Martínez Silva", "dni": "32654987"},
        {"nombres": "Carmen Rosa", "apellidos": "Díaz Vargas", "dni": "45698721"},
        {"nombres": "Miguel Ángel", "apellidos": "Flores Pinto", "dni": "56987412"},
        {"nombres": "Silvia Mariana", "apellidos": "Vásquez León", "dni": "65478932"},
        {"nombres": "Javier Eduardo", "apellidos": "Castro Guerra", "dni": "12536478"},
        {"nombres": "Diana Carolina", "apellidos": "Zúñiga Vera", "dni": "78945612"},
        {"nombres": "Héctor Manuel", "apellidos": "Herrera Soto", "dni": "96325874"},
        {"nombres": "Isabel Cristina", "apellidos": "Mendoza Farfán", "dni": "36985214"},
        {"nombres": "Sebastián Andrés", "apellidos": "Navarro Campos", "dni": None},
        {"nombres": "Gabriela Paola", "apellidos": "Quiroz Tapia", "dni": None},
    ]
    
    # Insertar datos básicos
    print("Insertando datos base...")
    facultades_obj = crear_registros(Facultad, facultades)
    grados_obj = crear_registros(Grado, grados)
    niveles_obj = crear_registros(Nivel, niveles)
    tipos_tesis_obj = crear_registros(TipoTesis, tipos_tesis)
    autores_obj = crear_registros(Autor, autores)
    asesores_obj = crear_registros(Asesor, asesores)
    jurados_obj = crear_registros(Jurado, jurados)
    
    # Crear Carreras (basadas en la UNAP)
    carreras = [
        {"nombre": "Ingeniería de Sistemas", "facultad": facultades_obj[0]},
        {"nombre": "Ingeniería Civil", "facultad": facultades_obj[0]},
        {"nombre": "Medicina Humana", "facultad": facultades_obj[1]},
        {"nombre": "Enfermería", "facultad": facultades_obj[2]},
        {"nombre": "Odontología", "facultad": facultades_obj[3]},
        {"nombre": "Ciencias Biológicas", "facultad": facultades_obj[4]},
        {"nombre": "Acuicultura", "facultad": facultades_obj[4]},
        {"nombre": "Educación Inicial", "facultad": facultades_obj[5]},
        {"nombre": "Educación Primaria", "facultad": facultades_obj[5]},
        {"nombre": "Educación Física", "facultad": facultades_obj[5]},
        {"nombre": "Educación Secundaria con mención en Ciencias Naturales", "facultad": facultades_obj[5]},
        {"nombre": "Educación Secundaria con mención en Ciencias Sociales", "facultad": facultades_obj[5]},
        {"nombre": "Educación Secundaria con mención en Idiomas Extranjeros", "facultad": facultades_obj[5]},
        {"nombre": "Educación Secundaria con mención en Lengua y Literatura", "facultad": facultades_obj[5]},
        {"nombre": "Educación Secundaria con mención en Matemática e Informática", "facultad": facultades_obj[5]},
        {"nombre": "Administración", "facultad": facultades_obj[6]},
        {"nombre": "Contabilidad", "facultad": facultades_obj[6]},
        {"nombre": "Economía", "facultad": facultades_obj[6]},
        {"nombre": "Negocios Internacionales y Turismo", "facultad": facultades_obj[6]},
        {"nombre": "Farmacia y Bioquímica", "facultad": facultades_obj[7]},
        {"nombre": "Derecho y Ciencias Políticas", "facultad": facultades_obj[8]},
        {"nombre": "Agronomía", "facultad": facultades_obj[9]},
    ]
    
    # Crear Disciplinas
    disciplinas = [
        {"codigo": "SIS001", "nombre": "Ingeniería de Software", "facultad": facultades_obj[0], "grado": grados_obj[0]},
        {"codigo": "SIS002", "nombre": "Redes y Comunicaciones", "facultad": facultades_obj[0], "grado": grados_obj[0]},
        {"codigo": "CIV001", "nombre": "Estructuras", "facultad": facultades_obj[0], "grado": grados_obj[0]},
        {"codigo": "MED001", "nombre": "Medicina Interna", "facultad": facultades_obj[1], "grado": grados_obj[0]},
        {"codigo": "MED002", "nombre": "Cirugía", "facultad": facultades_obj[1], "grado": grados_obj[0]},
        {"codigo": "ENF001", "nombre": "Cuidados Intensivos", "facultad": facultades_obj[2], "grado": grados_obj[0]},
        {"codigo": "ODO001", "nombre": "Ortodoncia", "facultad": facultades_obj[3], "grado": grados_obj[1]},
        {"codigo": "BIO001", "nombre": "Biología Molecular", "facultad": facultades_obj[4], "grado": grados_obj[2]},
        {"codigo": "EDU001", "nombre": "Tecnología Educativa", "facultad": facultades_obj[5], "grado": grados_obj[0]},
        {"codigo": "ADM001", "nombre": "Marketing", "facultad": facultades_obj[6], "grado": grados_obj[0]},
        {"codigo": "CON001", "nombre": "Finanzas Corporativas", "facultad": facultades_obj[6], "grado": grados_obj[1]},
        {"codigo": "ECO001", "nombre": "Macroeconomía", "facultad": facultades_obj[6], "grado": grados_obj[2]},
        {"codigo": "FAR001", "nombre": "Farmacología", "facultad": facultades_obj[7], "grado": grados_obj[0]},
        {"codigo": "DER001", "nombre": "Derecho Constitucional", "facultad": facultades_obj[8], "grado": grados_obj[1]},
        {"codigo": "AGR001", "nombre": "Edafología", "facultad": facultades_obj[9], "grado": grados_obj[0]},
    ]
    
    # Crear datos de Tesis
    tesis_datos = [
        {
            "titulo": "Desarrollo de un Sistema de Gestión de Repositorio de Tesis Universitarias usando Django y Bootstrap",
            "anio_emision": 2024,
            "disciplina": None,  # Se asignará después
            "nivel": None,       # Se asignará después
            "tipo": None,        # Se asignará después
            "carrera": None,     # Se asignará después
            "facultad": None,    # Se asignará después
            "grado": None,       # Se asignará después
            "estado": "aprobada",
            "autores_ids": [0, 1],  # Índices de autores_obj
            "asesores_ids": [0],    # Índices de asesores_obj
            "jurados_ids": [0, 1, 2]  # Índices de jurados_obj
        },
        {
            "titulo": "Implementación de un Algoritmo de Aprendizaje Profundo para la Detección Temprana de Enfermedades Cardíacas",
            "anio_emision": 2023,
            "disciplina": None,
            "nivel": None,
            "tipo": None,
            "carrera": None,
            "facultad": None,
            "grado": None,
            "estado": "aprobada",
            "autores_ids": [2],
            "asesores_ids": [1],
            "jurados_ids": [3, 4, 5]
        },
        {
            "titulo": "Análisis de la Efectividad de los Protocolos de Cuidados Intensivos en Pacientes con COVID-19",
            "anio_emision": 2022,
            "disciplina": None,
            "nivel": None,
            "tipo": None,
            "carrera": None,
            "facultad": None,
            "grado": None,
            "estado": "aprobada",
            "autores_ids": [3, 4],
            "asesores_ids": [2, 3],
            "jurados_ids": [6, 7, 8]
        },
        {
            "titulo": "Impacto de las Técnicas de Ortodoncia Moderna en el Tratamiento de Maloclusiones Severas",
            "anio_emision": 2023,
            "disciplina": None,
            "nivel": None,
            "tipo": None,
            "carrera": None,
            "facultad": None,
            "grado": None,
            "estado": "aprobada",
            "autores_ids": [5],
            "asesores_ids": [4],
            "jurados_ids": [0, 1, 9]
        },
        {
            "titulo": "Estudio Comparativo de Frameworks de Desarrollo Web: React, Angular y Vue",
            "anio_emision": 2023,
            "disciplina": None,
            "nivel": None,
            "tipo": None,
            "carrera": None,
            "facultad": None,
            "grado": None,
            "estado": "pendiente",
            "autores_ids": [6, 7],
            "asesores_ids": [5],
            "jurados_ids": [2, 3, 4]
        },
        {
            "titulo": "Evaluación de Estrategias de Marketing Digital para Pequeñas y Medianas Empresas",
            "anio_emision": 2024,
            "disciplina": None,
            "nivel": None,
            "tipo": None,
            "carrera": None,
            "facultad": None,
            "grado": None,
            "estado": "aprobada",
            "autores_ids": [8],
            "asesores_ids": [6, 7],
            "jurados_ids": [5, 6, 7]
        },
        {
            "titulo": "Análisis de la Jurisprudencia Constitucional sobre Derechos Fundamentales en el Perú",
            "anio_emision": 2023,
            "disciplina": None,
            "nivel": None,
            "tipo": None,
            "carrera": None,
            "facultad": None,
            "grado": None,
            "estado": "observada",
            "autores_ids": [9],
            "asesores_ids": [8],
            "jurados_ids": [8, 9, 0]
        },
        {
            "titulo": "Propiedades Bioquímicas de Plantas Medicinales Amazónicas y su Potencial Farmacológico",
            "anio_emision": 2022,
            "disciplina": None,
            "nivel": None,
            "tipo": None,
            "carrera": None,
            "facultad": None,
            "grado": None,
            "estado": "aprobada",
            "autores_ids": [0, 9],
            "asesores_ids": [9],
            "jurados_ids": [1, 2, 3]
        },
        {
            "titulo": "Estudio de la Calidad del Suelo en Cultivos Orgánicos y Convencionales",
            "anio_emision": 2024,
            "disciplina": None,
            "nivel": None,
            "tipo": None,
            "carrera": None,
            "facultad": None,
            "grado": None,
            "estado": "pendiente",
            "autores_ids": [1, 2],
            "asesores_ids": [0],
            "jurados_ids": [4, 5, 6]
        },
        {
            "titulo": "Desarrollo Sostenible y su Impacto en la Gestión Empresarial",
            "anio_emision": 2023,
            "disciplina": None,
            "nivel": None,
            "tipo": None,
            "carrera": None,
            "facultad": None,
            "grado": None,
            "estado": "aprobada",
            "autores_ids": [3, 5],
            "asesores_ids": [1, 4],
            "jurados_ids": [7, 8, 9]
        },
        {
            "titulo": "Efectos del Cambio Climático en la Agricultura Andina",
            "anio_emision": 2024,
            "disciplina": None,
            "nivel": None,
            "tipo": None,
            "carrera": None,
            "facultad": None,
            "grado": None,
            "estado": "pendiente",
            "autores_ids": [2, 6],
            "asesores_ids": [3, 5],
            "jurados_ids": [0, 1, 2]
        },
    ]
    
    # Insertar datos que dependen de relaciones
    print("Insertando datos con relaciones...")
    carreras_obj = crear_registros(Carrera, carreras)
    disciplinas_obj = crear_registros(Disciplina, disciplinas)
    
    # Asignar relaciones y valores correspondientes a las tesis
    print("Preparando datos de tesis...")
    
    # Tesis 1: Sistema de Gestión - Ingeniería de Sistemas
    tesis_datos[0]["disciplina"] = disciplinas_obj[0]  # Ingeniería de Software
    tesis_datos[0]["nivel"] = niveles_obj[0]           # Pregrado
    tesis_datos[0]["tipo"] = tipos_tesis_obj[0]        # Investigación Aplicada
    tesis_datos[0]["carrera"] = carreras_obj[0]        # Ingeniería de Sistemas
    tesis_datos[0]["facultad"] = facultades_obj[0]     # Facultad de Ingeniería
    tesis_datos[0]["grado"] = grados_obj[0]            # Bachiller
    
    # Tesis 2: Algoritmo Aprendizaje - Medicina
    tesis_datos[1]["disciplina"] = disciplinas_obj[3]  # Medicina Interna
    tesis_datos[1]["nivel"] = niveles_obj[3]           # Maestría
    tesis_datos[1]["tipo"] = tipos_tesis_obj[6]        # Investigación Experimental
    tesis_datos[1]["carrera"] = carreras_obj[2]        # Medicina Humana
    tesis_datos[1]["facultad"] = facultades_obj[1]     # Facultad de Medicina
    tesis_datos[1]["grado"] = grados_obj[1]            # Maestro
    
    # Tesis 3: Protocolos COVID - Enfermería
    tesis_datos[2]["disciplina"] = disciplinas_obj[5]  # Cuidados Intensivos
    tesis_datos[2]["nivel"] = niveles_obj[0]           # Pregrado
    tesis_datos[2]["tipo"] = tipos_tesis_obj[7]        # Investigación Descriptiva
    tesis_datos[2]["carrera"] = carreras_obj[3]        # Enfermería
    tesis_datos[2]["facultad"] = facultades_obj[2]     # Facultad de Enfermería
    tesis_datos[2]["grado"] = grados_obj[0]            # Bachiller
    
    # Tesis 4: Ortodoncia - Odontología
    tesis_datos[3]["disciplina"] = disciplinas_obj[6]  # Ortodoncia
    tesis_datos[3]["nivel"] = niveles_obj[4]           # Especialización
    tesis_datos[3]["tipo"] = tipos_tesis_obj[3]        # Monografía
    tesis_datos[3]["carrera"] = carreras_obj[4]        # Odontología
    tesis_datos[3]["facultad"] = facultades_obj[3]     # Facultad de Odontología
    tesis_datos[3]["grado"] = grados_obj[4]            # Especialista
    
    # Tesis 5: Frameworks Web - Ingeniería de Sistemas
    tesis_datos[4]["disciplina"] = disciplinas_obj[0]  # Ingeniería de Software
    tesis_datos[4]["nivel"] = niveles_obj[0]           # Pregrado
    tesis_datos[4]["tipo"] = tipos_tesis_obj[5]        # Estudio de Caso
    tesis_datos[4]["carrera"] = carreras_obj[0]        # Ingeniería de Sistemas
    tesis_datos[4]["facultad"] = facultades_obj[0]     # Facultad de Ingeniería
    tesis_datos[4]["grado"] = grados_obj[0]            # Bachiller
    
    # Tesis 6: Marketing Digital - Administración
    tesis_datos[5]["disciplina"] = disciplinas_obj[9]  # Marketing
    tesis_datos[5]["nivel"] = niveles_obj[0]           # Pregrado
    tesis_datos[5]["tipo"] = tipos_tesis_obj[8]        # Investigación Correlacional
    tesis_datos[5]["carrera"] = carreras_obj[15]       # Administración
    tesis_datos[5]["facultad"] = facultades_obj[6]     # Facultad de Ciencias Económicas
    tesis_datos[5]["grado"] = grados_obj[0]            # Bachiller
    
    # Tesis 7: Jurisprudencia - Derecho
    tesis_datos[6]["disciplina"] = disciplinas_obj[13] # Derecho Constitucional
    tesis_datos[6]["nivel"] = niveles_obj[3]           # Maestría
    tesis_datos[6]["tipo"] = tipos_tesis_obj[1]        # Investigación Básica
    tesis_datos[6]["carrera"] = carreras_obj[20]       # Derecho y Ciencias Políticas
    tesis_datos[6]["facultad"] = facultades_obj[8]     # Facultad de Derecho
    tesis_datos[6]["grado"] = grados_obj[1]            # Maestro
    
    # Tesis 8: Plantas Medicinales - Farmacia
    tesis_datos[7]["disciplina"] = disciplinas_obj[12] # Farmacología
    tesis_datos[7]["nivel"] = niveles_obj[2]           # Doctorado
    tesis_datos[7]["tipo"] = tipos_tesis_obj[2]        # Tesis Doctoral
    tesis_datos[7]["carrera"] = carreras_obj[19]       # Farmacia y Bioquímica
    tesis_datos[7]["facultad"] = facultades_obj[7]     # Facultad de Farmacia
    tesis_datos[7]["grado"] = grados_obj[2]            # Doctor
    
    # Tesis 9: Calidad del Suelo - Agronomía
    tesis_datos[8]["disciplina"] = disciplinas_obj[14] # Edafología
    tesis_datos[8]["nivel"] = niveles_obj[0]           # Pregrado
    tesis_datos[8]["tipo"] = tipos_tesis_obj[6]        # Investigación Experimental
    tesis_datos[8]["carrera"] = carreras_obj[21]       # Agronomía
    tesis_datos[8]["facultad"] = facultades_obj[9]     # Facultad de Agronomía
    tesis_datos[8]["grado"] = grados_obj[0]            # Bachiller
    
    # Tesis 10: Tecnologías Educativas - Educación
    tesis_datos[9]["disciplina"] = disciplinas_obj[8]  # Tecnología Educativa
    tesis_datos[9]["nivel"] = niveles_obj[3]           # Maestría
    tesis_datos[9]["tipo"] = tipos_tesis_obj[4]        # Proyecto de Investigación
    tesis_datos[9]["carrera"] = carreras_obj[7]        # Educación Inicial
    tesis_datos[9]["facultad"] = facultades_obj[5]     # Facultad de Educación
    tesis_datos[9]["grado"] = grados_obj[1]            # Maestro
    
    # Crear las tesis con sus relaciones
    print("Creando tesis...")
    tesis_objs = []
    
    for i, tesis_data in enumerate(tesis_datos):
        try:
            # Copiar los datos básicos sin las relaciones M2M
            tesis_dict = {
                "titulo": tesis_data["titulo"],
                "anio_emision": tesis_data["anio_emision"],
                "disciplina": tesis_data["disciplina"],
                "nivel": tesis_data["nivel"],
                "tipo": tesis_data["tipo"],
                "carrera": tesis_data["carrera"],
                "facultad": tesis_data["facultad"],
                "grado": tesis_data["grado"],
                "estado": tesis_data["estado"],
                # Crear archivos dummy (solo para pruebas)
                "tesis_pdf": f"tesis_pdf/tesis_ejemplo_{i+1}.pdf",
                "formulario_autorizacion_pdf": f"autorizaciones/autorizacion_{i+1}.pdf",
                "constancia_similitud_pdf": f"similitud/similitud_{i+1}.pdf",
                "acta_conformidad_pdf": f"actas/acta_{i+1}.pdf"
            }
            
            # Crear la tesis
            tesis = Tesis.objects.create(**tesis_dict)
            
            # Añadir relaciones M2M
            for autor_idx in tesis_data["autores_ids"]:
                tesis.autores.add(autores_obj[autor_idx])
                
            for asesor_idx in tesis_data["asesores_ids"]:
                tesis.asesores.add(asesores_obj[asesor_idx])
                
            for jurado_idx in tesis_data["jurados_ids"]:
                tesis.jurados.add(jurados_obj[jurado_idx])
            
            tesis_objs.append(tesis)
            print(f"  - Creada tesis: {tesis.titulo}")
            
        except Exception as e:
            print(f"  - Error al crear tesis {i+1}: {e}")
    
    print("Carga de datos iniciales completada con éxito.")
    
if __name__ == '__main__':
    main()
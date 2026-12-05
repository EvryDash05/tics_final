"""
Módulo RPA para extracción y procesamiento automatizado de CVs.

Este módulo proporciona funcionalidades para:
- Extraer texto de archivos PDF y DOCX
- Parsear información clave mediante expresiones regulares
- Procesar carpetas completas de CVs y retornar datos estructurados

Ejemplo de uso:
    from src.rpa_module import process_folder, process_single_cv
    
    resultados = process_folder("data/sample_cvs", ["Python", "Docker", "AWS"])
"""

# Importación de funciones de alto nivel (API pública del módulo)
try:
    from .cv_processor import process_single_cv, process_folder
    from .regex_parser import (
        extract_email,
        extract_phone,
        extract_experience_years,
        extract_skills,
    )
    from .pdf_extractor import extract_text as extract_pdf_text
    from .docx_extractor import extract_text as extract_docx_text
except ImportError:
    # Fallback para importación directa (cuando el módulo está en el path)
    from cv_processor import process_single_cv, process_folder
    from regex_parser import (
        extract_email,
        extract_phone,
        extract_experience_years,
        extract_skills,
    )
    from pdf_extractor import extract_text as extract_pdf_text
    from docx_extractor import extract_text as extract_docx_text

# Definición de la API pública (lo que se exporta con `from rpa_module import *`)
__all__ = [
    # Funciones principales de procesamiento
    "process_single_cv",
    "process_folder",
    # Parsers de regex
    "extract_email",
    "extract_phone",
    "extract_experience_years",
    "extract_skills",
    # Extractores de texto (con alias)
    "extract_pdf_text",
    "extract_docx_text",
]

# Metadata del módulo
__version__ = "1.0.0"
__author__ = "AutoSelect HR Team"
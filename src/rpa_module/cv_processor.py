# src/rpa_module/cv_processor.py
import os
from typing import List, Dict, Any

from . import pdf_extractor
from . import docx_extractor
from . import regex_parser

def process_single_cv(file_path: str, job_skills: List[str], original_filename:str) -> Dict[str, Any]:
    """
    Procesa un único CV y retorna un diccionario con los datos estructurados.
    """
    filename = os.path.basename(file_path)
    ext = os.path.splitext(filename)[1].lower()
    
    # 1. Extracción de texto según el formato
    if ext == '.pdf':
        raw_text = pdf_extractor.extract_text(file_path)
    elif ext == '.docx':
        raw_text = docx_extractor.extract_text(file_path)
    else:
        raise ValueError(f"Formato de archivo no soportado: {ext}. Solo se aceptan PDF y DOCX.")
    
    if not raw_text:
        raise ValueError(f"No se pudo extraer texto del archivo: {filename}")

    # 2. Parseo de datos con Regex
    # Nota: Extraer el "Nombre" exacto solo con Regex es difícil por la variedad de formatos.
    # Usaremos la primera línea no vacía como heurística para el prototipo.
    first_line = next((line.strip() for line in raw_text.split('\n') if line.strip()), "Desconocido")

    structured_data = {
        "nombre": first_line,
        "email": regex_parser.extract_email(raw_text),
        "telefono": regex_parser.extract_phone(raw_text),
        "experiencia_anios": regex_parser.extract_experience_years(raw_text),
        "habilidades": regex_parser.extract_skills(raw_text, job_skills),
        "ultimo_puesto": regex_parser.extract_last_position(raw_text),
        "empresa_actual": regex_parser.extract_current_company(raw_text),
        "archivo_origen": filename
    }
    
    return structured_data

def process_folder(folder_path: str, job_skills: List[str]) -> List[Dict[str, Any]]:
    """
    Procesa todos los CVs en una carpeta y retorna una lista de diccionarios.
    """
    results = []
    supported_extensions = ('.pdf', '.docx')
    
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(supported_extensions):
            file_path = os.path.join(folder_path, filename)
            try:
                data = process_single_cv(file_path, job_skills)
                results.append(data)
            except Exception as e:
                print(f"Error procesando {filename}: {e}")
                
    return results
# src/rpa_module/docx_extractor.py
from docx import Document

def extract_text(file_path: str) -> str:
    """
    Extrae el texto de los párrafos de un archivo Word (.docx).
    """
    try:
        doc = Document(file_path)
        # Unimos todos los párrafos con saltos de línea
        text = "\n".join([para.text for para in doc.paragraphs])
        return text.strip()
    except Exception as e:
        print(f"Error al leer el DOCX {file_path}: {e}")
        return ""
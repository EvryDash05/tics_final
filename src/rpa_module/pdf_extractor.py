# src/rpa_module/pdf_extractor.py
import pdfplumber

def extract_text(file_path: str) -> str:
    """
    Extrae todo el texto de un archivo PDF página por página.
    """
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Error al leer el PDF {file_path}: {e}")
        return ""
    
    return text.strip()
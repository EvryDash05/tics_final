# test_rpa.py (En la raíz del proyecto)
import os
from src.rpa_module.cv_processor import process_folder

# 1. Crea una carpeta 'data/sample_cvs' y pon 1 o 2 CVs de prueba (PDF o DOCX) dentro.
# Si no tienes, puedes crear un .docx simple con tu nombre, email, teléfono y "5 años de experiencia en Python".

FOLDER_PATH = "data/sample_cvs"
JOB_SKILLS = ["Python", "Docker", "AWS", "SQL", "FastAPI", "React"]

if __name__ == "__main__":
    if not os.path.exists(FOLDER_PATH):
        os.makedirs(FOLDER_PATH)
        print(f"Por favor, coloca algunos CVs de prueba en la carpeta: {FOLDER_PATH}")
    else:
        print("Iniciando extracción RPA...")
        results = process_folder(FOLDER_PATH, JOB_SKILLS)
        
        print(f"\n✅ Se procesaron {len(results)} CVs exitosamente.\n")
        for res in results:
            print("-" * 40)
            for key, value in res.items():
                print(f"{key}: {value}")
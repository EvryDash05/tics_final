# src/rpa_module/regex_parser.py
import re
from datetime import datetime
from typing import List, Optional

def extract_email(text: str) -> str:
    """Busca un patrón de correo electrónico."""
    match = re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)
    return match.group(0) if match else "No detectado"

def extract_phone(text: str) -> Optional[str]:
    """Busca un patrón de teléfono."""
    match = re.search(r'\+?\d[\d -]{8,12}\d', text)
    return match.group(0).strip() if match else None

def extract_experience_years(text: str) -> int:
    """
    Extrae años de experiencia con 2 estrategias:
    1. Búsqueda explícita: "5 años de experiencia"
    2. Cálculo desde fechas laborales: "Marzo 2025 - Enero 2026" → ~1 año
    """
    # Estrategia 1: Búsqueda explícita
    explicit_match = re.search(
        r'(\d+)\s*(?:año|años|year|years|anos)\b',
        text,
        re.IGNORECASE
    )
    if explicit_match:
        return int(explicit_match.group(1))
    
    # Estrategia 2: Calcular desde fechas de experiencia laboral
    meses = {
        'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4, 'mayo': 5, 'junio': 6,
        'julio': 7, 'agosto': 8, 'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12,
        'january': 1, 'february': 2, 'march': 3, 'april': 4, 'june': 6, 'july': 7,
        'august': 8, 'september': 9, 'october': 10, 'november': 11, 'december': 12
    }
    
    # Patrón: "Mes Año - Mes Año" o "Mes Año - Actualidad"
    pattern = r'([A-Za-z]+)\s+(\d{4})\s*[-–]\s*([A-Za-z]+)\s+(\d{4}|Actualidad|Present)'
    
    # Buscar sección de experiencia
    exp_section = re.search(
        r'Experiencia\s+Profesional\s*\n(.*?)(?:Educación|Habilidades|Certificados)',
        text,
        re.DOTALL | re.IGNORECASE
    )
    
    if exp_section:
        exp_text = exp_section.group(1)
        exp_matches = re.findall(pattern, exp_text, re.IGNORECASE)
        
        if exp_matches:
            mes_inicio_str, year_inicio_str, mes_fin_str, year_fin_str = exp_matches[0]
            year_inicio = int(year_inicio_str)
            
            if year_fin_str.isdigit():
                year_fin = int(year_fin_str)
            else:
                year_fin = datetime.now().year
            
            mes_inicio = meses.get(mes_inicio_str.lower(), 1)
            mes_fin = meses.get(mes_fin_str.lower(), 12)
            
            # ✅ Calcular diferencia en meses y redondear
            meses_diff = (year_fin - year_inicio) * 12 + (mes_fin - mes_inicio)
            years = round(meses_diff / 12)  # Redondeo: >= 6 meses = 1 año
            
            return max(0, years)
    
    return 0

def extract_last_position(text: str) -> Optional[str]:
    """Extrae el puesto buscando la línea exacta debajo de 'Experiencia Profesional'."""
    match = re.search(r'Experiencia\s+Profesional\s*\n\s*(.*?)\n', text, re.IGNORECASE)
    if match:
        line = match.group(1).strip()
        if '|' in line:
            return line.split('|')[0].strip()
        return line[:80]
    return None

def extract_current_company(text: str) -> Optional[str]:
    """Extrae la empresa buscando la línea exacta debajo de 'Experiencia Profesional'."""
    match = re.search(r'Experiencia\s+Profesional\s*\n\s*(.*?)\n', text, re.IGNORECASE)
    if match:
        line = match.group(1).strip()
        if '|' in line:
            return line.split('|')[1].strip()
    return None

def extract_skills(text: str, target_skills: List[str]) -> List[str]:
    """
    Extrae habilidades técnicas del CV comparando con la lista objetivo.
    Maneja el formato con (cid:127) y listas separadas por comas.
    """
    found_skills = []
    text_lower = text.lower()
    
    for skill in target_skills:
        skill_lower = skill.lower()
        
        # Para skills con caracteres especiales (C#, Node.js, .NET, etc.)
        if any(char in skill for char in ['#', '.', '+']):
            if skill_lower in text_lower:
                found_skills.append(skill)
        else:
            # Búsqueda con word boundary
            if re.search(r'\b' + re.escape(skill_lower) + r'\b', text_lower):
                found_skills.append(skill)
    
    # Eliminar duplicados preservando orden
    seen = set()
    unique = []
    for s in found_skills:
        if s not in seen:
            seen.add(s)
            unique.append(s)
    
    return unique
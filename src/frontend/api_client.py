# src/frontend/api_client.py
import requests
import streamlit as st

# Configuración base
API_BASE_URL = "http://localhost:8000/api/v1"

@st.cache_data(ttl=60) # Cachea los datos por 60 segundos para fluidez
def get_candidates():
    """Obtiene todos los candidatos de la base de datos"""
    try:
        response = requests.get(f"{API_BASE_URL}/candidates", timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error al conectar con el backend: {e}")
        return []

@st.cache_data(ttl=60)
def get_statistics():
    """Obtiene las estadísticas generales"""
    try:
        response = requests.get(f"{API_BASE_URL}/statistics", timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error al obtener estadísticas: {e}")
        return {}

def analyze_single_cv(file):
    """Envía un archivo CV al backend para análisis"""
    try:
        files = {"file": (file.name, file, file.type)}
        response = requests.post(f"{API_BASE_URL}/analyze-cv", files=files, timeout=60)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error al analizar el CV: {e}")
        return None

def analyze_batch(folder_path):
    """Envía una ruta de carpeta para análisis batch"""
    try:
        data = {"folder_path": folder_path}
        response = requests.post(f"{API_BASE_URL}/analyze-batch", data=data, timeout=120)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error en el análisis batch: {e}")
        return None
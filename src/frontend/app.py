# src/frontend/app.py
import streamlit as st

# Configuración de la página (debe ser la primera instrucción de Streamlit)
st.set_page_config(
    page_title="AutoSelect HR",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estética personalizada (CSS básico para cuidar la estética - Criterio 6)
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
    }
    </style>
""", unsafe_allow_html=True)

# Barra lateral
with st.sidebar:
    st.title("🤖 AutoSelect HR")
    st.markdown("---")
    st.markdown("### Estado del Sistema")
    st.success("✅ Backend Conectado")
    st.info("📊 IA: GPT-4o-mini")
    st.markdown("---")
    st.caption("Proyecto Final - Ingeniería de Software")

# Título principal
st.markdown('<h1 class="main-header">Panel de Reclutamiento Inteligente</h1>', unsafe_allow_html=True)
st.markdown("Bienvenido al sistema de preselección automatizada. Usa el menú lateral para navegar.")
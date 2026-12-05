# src/frontend/pages/1_📤_Cargar_y_Analizar.py
import streamlit as st
from frontend.api_client import analyze_single_cv, analyze_batch
import os

st.header("📤 Cargar y Analizar Candidatos")
st.markdown("Sube los currículums para que el bot RPA y la IA los procesen.")

tab1, tab2 = st.tabs(["📄 Análisis Individual", "📂 Análisis por Lote (Batch)"])

# --- TAB 1: Individual ---
with tab1:
    st.subheader("Analizar un único CV")
    uploaded_file = st.file_uploader("Selecciona un archivo PDF o DOCX", type=['pdf', 'docx'])
    
    if uploaded_file is not None:
        st.success(f"Archivo cargado: **{uploaded_file.name}**")
        
        if st.button("🚀 Analizar Candidato", type="primary"):
            with st.spinner("Extrayendo datos con RPA y evaluando con IA..."):
                # Barra de progreso simulada para respuesta en tiempo real
                progress = st.progress(0)
                for i in range(100):
                    progress.progress(i + 1)
                
                result = analyze_single_cv(uploaded_file)
                progress.empty()
            
            if result:
                st.subheader("🏆 Resultados de la Evaluación")
                col1, col2, col3 = st.columns(3)
                col1.metric("Match Score", f"{result['evaluacion']['match_score']}/100")
                col2.metric("Estado", result['evaluacion']['status'])
                col3.metric("Tiempo", f"{result['tiempo_procesamiento_segundos']}s")
                
                st.subheader("📝 Feedback de la IA")
                st.info(result['evaluacion']['feedback'])
                
                st.subheader("📧 Correo Generado")
                with st.expander("Ver borrador del correo"):
                    st.write(f"**Asunto:** {result['evaluacion']['email_subject']}")
                    st.write(result['evaluacion']['email_body'])

# --- TAB 2: Batch ---
with tab2:
    st.subheader("Analizar carpeta completa de CVs")
    folder_path = st.text_input("Ruta de la carpeta (ej: data/sample_cvs)", value="data/sample_cvs")
    
    if st.button("⚡ Procesar Lote Completo", type="primary"):
        if not os.path.exists(folder_path):
            st.error("La carpeta no existe.")
        else:
            with st.spinner("Procesando múltiples candidatos..."):
                result = analyze_batch(folder_path)
            
            if result:
                st.success(f"✅ Procesados: {result['total_procesados']} | Entrevista: {result['total_entrevista']} | Rechazo: {result['total_rechazo']}")
                st.info(f"Tiempo total: {result['tiempo_total_segundos']} segundos")
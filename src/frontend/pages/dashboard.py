# src/frontend/pages/2_📊_Dashboard.py
import streamlit as st
import pandas as pd
from frontend.api_client import get_candidates, get_statistics

st.header("📊 Dashboard de Reclutamiento")
st.markdown("Métricas en tiempo real de los candidatos procesados.")

# Cargar datos
stats = get_statistics()
candidates = get_candidates()

if stats and candidates:
    # --- Métricas Superiores ---
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Candidatos", stats.get("total_candidatos", 0))
    col2.metric("A Entrevista", stats.get("total_entrevista", 0), delta="+1")
    col3.metric("Rechazados", stats.get("total_rechazo", 0))
    col4.metric("Score Promedio", stats.get("score_promedio", 0))

    st.markdown("---")
    
    # --- Gráficos ---
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.subheader("Distribución de Estados")
        status_counts = pd.DataFrame([
            {"Estado": "Entrevista", "Cantidad": stats.get("total_entrevista", 0)},
            {"Estado": "Rechazo", "Cantidad": stats.get("total_rechazo", 0)}
        ])
        st.bar_chart(status_counts.set_index("Estado"))

    with col_chart2:
        st.subheader("Top 5 Candidatos por Score")
        top_5 = pd.DataFrame(candidates[:5])
        if not top_5.empty:
            st.bar_chart(top_5.set_index("nombre")["match_score"])

    st.markdown("---")
    
    # --- Tabla de Datos ---
    st.subheader("📋 Lista Detallada de Candidatos")
    
    # Preparar DataFrame para Streamlit (ocultar campos largos como el body del email)
    df = pd.DataFrame(candidates)
    columns_to_show = ["nombre", "email", "experiencia_anios", "match_score", "status", "ultimo_puesto"]
    existing_cols = [col for col in columns_to_show if col in df.columns]
    
    st.dataframe(
        df[existing_cols],
        use_container_width=True,
        hide_index=True,
        column_config={
            "match_score": st.column_config.ProgressColumn(
                "Score",
                help="Puntaje de coincidencia con el puesto",
                format="%d",
                min_value=0,
                max_value=100,
            ),
            "status": st.column_config.TextColumn(
                "Estado",
                help="Decisión del sistema"
            )
        }
    )
else:
    st.warning("No hay candidatos en la base de datos. Ve a la pestaña 'Cargar y Analizar' para procesar CVs.")
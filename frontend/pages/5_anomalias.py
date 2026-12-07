import pandas as pd
import streamlit as st

from components.sidebar import render_sidebar
from utils.api import get, post
from utils.auth import require_auth

require_auth()

st.set_page_config(page_title="Anomalias | FinSight AI", page_icon="⚠️", layout="wide")
render_sidebar()
st.title("⚠️ Deteccion de Anomalias")

tab_detect, tab_history = st.tabs(["Detectar", "Historial"])

with tab_detect:
    st.subheader("Ejecutar Deteccion de Anomalias")
    contamination = st.slider(
        "Tasa de contaminacion esperada (%)",
        min_value=1, max_value=20, value=5,
        help="Porcentaje esperado de transacciones anomalas",
    )

    if st.button("🔍 Detectar Anomalias", type="primary"):
        with st.spinner("Analizando transacciones..."):
            result = post(f"/anomalies/detect?contamination={contamination / 100}")
            if result and result.get("success"):
                anomalies = result.get("anomalies", [])
                severity = result.get("severity_counts", {})

                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Total Anomalias", result.get("total_anomalies", 0))
                c2.metric("🔴 Alta", severity.get("high", 0))
                c3.metric("🟡 Media", severity.get("medium", 0))
                c4.metric("🟢 Baja", severity.get("low", 0))

                if anomalies:
                    df = pd.DataFrame(anomalies)
                    display_cols = ["date", "amount", "type", "category", "severity", "anomaly_score", "explanation"]
                    available = [c for c in display_cols if c in df.columns]

                    severity_colors = {"high": "🔴", "medium": "🟡", "low": "🟢"}
                    if "severity" in df.columns:
                        df["severity"] = df["severity"].map(lambda s: f"{severity_colors.get(s, '')} {s}")

                    st.dataframe(df[available], use_container_width=True, hide_index=True)
            elif result:
                st.error(result.get("error", "Error en la deteccion"))
            else:
                st.error("Error de conexion")

with tab_history:
    st.subheader("Anomalias Detectadas Previamente")
    history = get("/anomalies/history")
    if history:
        st.metric("Total registradas", len(history))
        df = pd.DataFrame(history)
        display_cols = ["severity", "anomaly_score", "explanation", "is_reviewed", "created_at"]
        available = [c for c in display_cols if c in df.columns]
        st.dataframe(df[available], use_container_width=True, hide_index=True)
    else:
        st.info("No hay anomalias registradas. Ejecute una deteccion primero.")

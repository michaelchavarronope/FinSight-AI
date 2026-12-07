import streamlit as st

from utils.api import get
from utils.auth import logout


def render_sidebar():
    with st.sidebar:
        st.markdown("### 📊 FinSight AI")
        user = get("/users/me")
        if user:
            st.caption(f"👤 {user.get('full_name') or user['email']}")
            company = get("/users/company")
            if company:
                st.caption(f"🏢 {company['name']}")
        st.divider()
        st.page_link("pages/1_dashboard.py", label="📊 Dashboard")
        st.page_link("pages/2_datos.py", label="📁 Datos")
        st.page_link("pages/3_analisis.py", label="📈 Analisis")
        st.page_link("pages/4_predicciones.py", label="🔮 Predicciones")
        st.page_link("pages/5_anomalias.py", label="⚠️ Anomalias")
        st.page_link("pages/6_liquidez.py", label="💰 Liquidez")
        st.page_link("pages/7_configuracion.py", label="⚙️ Configuracion")
        st.page_link("pages/8_asistente.py", label="🤖 Asistente IA")
        st.divider()
        if st.button("🚪 Cerrar Sesion", use_container_width=True):
            logout()

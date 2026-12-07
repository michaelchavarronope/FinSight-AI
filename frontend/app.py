import streamlit as st

st.set_page_config(
    page_title="FinSight AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "token" in st.session_state:
    st.switch_page("pages/1_dashboard.py")

st.markdown(
    """
    <style>
    .login-container {max-width: 400px; margin: 80px auto; padding: 2rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    st.markdown("## 📊 FinSight AI")
    st.markdown("**Plataforma de Inteligencia Financiera para PYMEs**")
    st.divider()

    from utils.api import login

    with st.form("login_form"):
        email = st.text_input("Email", placeholder="admin@techsolutions.com")
        password = st.text_input("Contraseña", type="password", placeholder="••••••••")
        submitted = st.form_submit_button("Iniciar Sesion", use_container_width=True)

        if submitted:
            if not email or not password:
                st.error("Ingrese email y contraseña")
            else:
                result = login(email, password)
                if result:
                    st.session_state["token"] = result["access_token"]
                    st.rerun()
                else:
                    st.error("Credenciales incorrectas")

    st.caption("Demo: admin@techsolutions.com / demo1234")

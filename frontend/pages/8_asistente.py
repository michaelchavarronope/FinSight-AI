import streamlit as st

from components.sidebar import render_sidebar
from utils.api import post
from utils.auth import require_auth

require_auth()

st.set_page_config(page_title="Asistente IA | FinSight AI", page_icon="🤖", layout="wide")
render_sidebar()
st.title("🤖 Asistente FinSight AI")
st.caption("Pregunta sobre tus finanzas en lenguaje natural")

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

if "assistant_welcome" not in st.session_state:
    welcome = post("/assistant/query", json={"message": ""})
    if welcome:
        st.session_state.chat_messages.append(
            {"role": "assistant", "content": welcome["answer"]}
        )
    st.session_state.assistant_welcome = True

for msg in st.session_state.chat_messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Escribe tu pregunta..."):
    st.session_state.chat_messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analizando..."):
            response = post("/assistant/query", json={"message": prompt})
        if response:
            st.markdown(response["answer"])
            st.session_state.chat_messages.append(
                {"role": "assistant", "content": response["answer"]}
            )
        else:
            error_msg = "❌ Error al procesar tu consulta. Intenta de nuevo."
            st.markdown(error_msg)
            st.session_state.chat_messages.append(
                {"role": "assistant", "content": error_msg}
            )

with st.sidebar:
    st.divider()
    st.markdown("### Sugerencias")
    suggestions = [
        "¿Como va mi empresa?",
        "¿Donde gasto mas?",
        "¿Cual es mi nivel de riesgo?",
        "¿Cual es la tendencia de ingresos?",
        "¿Cuanto efectivo tengo?",
    ]
    for s in suggestions:
        if st.button(s, key=f"sug_{s}", use_container_width=True):
            st.session_state.chat_messages.append({"role": "user", "content": s})
            response = post("/assistant/query", json={"message": s})
            if response:
                st.session_state.chat_messages.append(
                    {"role": "assistant", "content": response["answer"]}
                )
            st.rerun()

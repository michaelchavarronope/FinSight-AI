import streamlit as st


def require_auth():
    if "token" not in st.session_state:
        st.switch_page("app.py")


def logout():
    st.session_state.pop("token", None)
    st.session_state.pop("user", None)
    st.rerun()

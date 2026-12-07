import pandas as pd
import streamlit as st

from components.sidebar import render_sidebar
from utils.api import get, post
from utils.auth import require_auth

require_auth()

st.set_page_config(page_title="Datos | FinSight AI", page_icon="📁", layout="wide")
render_sidebar()
st.title("📁 Gestion de Datos")

tab_upload, tab_transactions, tab_history = st.tabs(["Cargar Datos", "Transacciones", "Historial de Importaciones"])

with tab_upload:
    st.subheader("Importar archivo CSV o Excel")
    uploaded = st.file_uploader("Seleccione archivo", type=["csv", "xlsx", "xls"])

    if uploaded:
        st.info(f"Archivo: {uploaded.name} ({uploaded.size / 1024:.1f} KB)")
        if st.button("Procesar Archivo", type="primary"):
            with st.spinner("Procesando..."):
                import httpx
                token = st.session_state.get("token", "")
                r = httpx.post(
                    "http://localhost:8000/api/v1/imports/upload",
                    headers={"Authorization": f"Bearer {token}"},
                    files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type)},
                    timeout=60.0,
                )
                if r.status_code == 200:
                    result = r.json()
                    st.success(f"✅ Importados: {result['imported']} | Duplicados: {result['duplicates']} | Errores: {result['errors']}")
                    if result.get("error_details"):
                        with st.expander("Ver errores"):
                            for err in result["error_details"]:
                                st.warning(f"Fila {err['row']}: {err['message']}")
                else:
                    st.error("Error al procesar el archivo")

    st.divider()
    st.markdown("**Formato esperado:** date, type, category, amount, description, reference")
    st.markdown("Descargue la [plantilla CSV](http://localhost:8000/api/v1/imports/template)")

with tab_transactions:
    st.subheader("Transacciones")

    fc1, fc2, fc3, fc4 = st.columns(4)
    tx_type = fc1.selectbox("Tipo", ["Todos", "income", "expense"])
    date_from = fc2.date_input("Desde", value=None)
    date_to = fc3.date_input("Hasta", value=None)
    page_size = fc4.selectbox("Por pagina", [25, 50, 100], index=0)

    params = {"limit": page_size, "skip": 0}
    if tx_type != "Todos":
        params["type"] = tx_type
    if date_from:
        params["date_from"] = str(date_from)
    if date_to:
        params["date_to"] = str(date_to)

    result = get("/transactions/", params=params)
    if result:
        txs = result.get("items", result) if isinstance(result, dict) else result
        if txs:
            df = pd.DataFrame(txs)
            display_cols = [c for c in ["date", "type", "category_name", "amount", "description", "reference"] if c in df.columns]
            st.dataframe(
                df[display_cols] if display_cols else df,
                use_container_width=True,
                hide_index=True,
            )
            st.caption(f"Mostrando {len(txs)} transacciones")
        else:
            st.info("No hay transacciones con los filtros seleccionados")
    else:
        st.error("Error al cargar transacciones")

with tab_history:
    st.subheader("Historial de Importaciones")
    history = get("/imports/history")
    if history:
        for imp in history:
            with st.expander(f"📄 {imp.get('filename', 'Archivo')} — {imp.get('status', 'N/A')}"):
                ic1, ic2, ic3 = st.columns(3)
                ic1.metric("Importados", imp.get("total_imported", 0))
                ic2.metric("Duplicados", imp.get("total_duplicates", 0))
                ic3.metric("Errores", imp.get("total_errors", 0))
                st.caption(f"Fecha: {imp.get('created_at', 'N/A')}")
    else:
        st.info("No hay importaciones registradas")

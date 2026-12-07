import pandas as pd
import streamlit as st

from components.sidebar import render_sidebar
from utils.api import get, post, put
from utils.auth import require_auth

require_auth()

st.set_page_config(page_title="Configuracion | FinSight AI", page_icon="⚙️", layout="wide")
render_sidebar()
st.title("⚙️ Configuracion")

tab_profile, tab_company, tab_accounts, tab_categories = st.tabs([
    "Perfil", "Empresa", "Cuentas", "Categorias",
])

with tab_profile:
    st.subheader("Mi Perfil")
    user = get("/users/me")
    if user:
        with st.form("profile_form"):
            full_name = st.text_input("Nombre completo", value=user.get("full_name", "") or "")
            email = st.text_input("Email", value=user["email"])
            if st.form_submit_button("Actualizar Perfil"):
                result = put("/users/me", json={"full_name": full_name, "email": email})
                if result and "id" in result:
                    st.success("Perfil actualizado")
                else:
                    st.error(result.get("detail", "Error") if result else "Error")

        st.divider()
        st.subheader("Cambiar Contraseña")
        with st.form("password_form"):
            current = st.text_input("Contraseña actual", type="password")
            new_pass = st.text_input("Nueva contraseña", type="password")
            confirm = st.text_input("Confirmar nueva contraseña", type="password")
            if st.form_submit_button("Cambiar Contraseña"):
                if new_pass != confirm:
                    st.error("Las contraseñas no coinciden")
                elif len(new_pass) < 6:
                    st.error("La contraseña debe tener al menos 6 caracteres")
                else:
                    result = post("/users/me/change-password", json={
                        "current_password": current,
                        "new_password": new_pass,
                    })
                    if result is None:
                        st.success("Contraseña cambiada exitosamente")
                    else:
                        st.error(result.get("detail", "Error al cambiar contraseña"))

with tab_company:
    st.subheader("Datos de la Empresa")
    company = get("/users/company")
    if company:
        with st.form("company_form"):
            name = st.text_input("Nombre", value=company["name"])
            industry = st.text_input("Industria", value=company.get("industry", "") or "")
            currency = st.text_input("Moneda", value=company.get("currency", "COP"))
            st.text_input("NIT", value=company.get("tax_id", ""), disabled=True)
            if st.form_submit_button("Actualizar Empresa"):
                result = put("/users/company", json={"name": name, "industry": industry, "currency": currency})
                if result and "id" in result:
                    st.success("Empresa actualizada")
                else:
                    st.error(result.get("detail", "Error") if result else "Error")

with tab_accounts:
    st.subheader("Cuentas Financieras")
    accounts = get("/accounts/")
    if accounts:
        for acc in accounts:
            with st.expander(f"{'🟢' if acc['is_active'] else '🔴'} {acc['name']} ({acc['account_type']})"):
                st.text(f"Saldo inicial: ${acc['initial_balance']:,.0f}")
                st.text(f"Estado: {'Activa' if acc['is_active'] else 'Inactiva'}")
    else:
        st.info("No hay cuentas registradas")

    st.divider()
    st.subheader("Nueva Cuenta")
    with st.form("account_form"):
        acc_name = st.text_input("Nombre de la cuenta")
        acc_type = st.selectbox("Tipo", ["bank", "cash", "credit", "other"])
        balance = st.number_input("Saldo inicial", value=0.0, step=100000.0)
        if st.form_submit_button("Crear Cuenta"):
            result = post("/accounts/", json={"name": acc_name, "account_type": acc_type, "initial_balance": str(balance)})
            if result and "id" in result:
                st.success(f"Cuenta '{acc_name}' creada")
                st.rerun()
            else:
                st.error("Error al crear la cuenta")

with tab_categories:
    st.subheader("Categorias Financieras")
    fc1, fc2 = st.columns(2)
    cat_filter = fc1.selectbox("Filtrar por tipo", ["Todos", "income", "expense"])
    params = {} if cat_filter == "Todos" else {"type": cat_filter}
    categories = get("/categories/", params=params)
    if categories:
        df = pd.DataFrame(categories)
        display_cols = [c for c in ["name", "type", "created_at"] if c in df.columns]
        st.dataframe(df[display_cols], use_container_width=True, hide_index=True)
    else:
        st.info("No hay categorias")

    st.divider()
    st.subheader("Nueva Categoria")
    with st.form("category_form"):
        cat_name = st.text_input("Nombre")
        cat_type = st.selectbox("Tipo", ["expense", "income"])
        if st.form_submit_button("Crear Categoria"):
            result = post("/categories/", json={"name": cat_name, "type": cat_type})
            if result and "id" in result:
                st.success(f"Categoria '{cat_name}' creada")
                st.rerun()
            else:
                st.error("Error al crear la categoria")

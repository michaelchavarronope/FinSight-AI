import streamlit as st

from components.sidebar import render_sidebar
from utils.api import get, post
from utils.auth import require_auth
from utils.charts import forecast_chart

require_auth()

st.set_page_config(page_title="Predicciones | FinSight AI", page_icon="🔮", layout="wide")
render_sidebar()
st.title("🔮 Predicciones")

MODEL_LABELS = {
    "income_forecast": "Ingresos",
    "expense_forecast": "Gastos",
    "cashflow": "Flujo de Caja",
}

tab_train, tab_forecast = st.tabs(["Entrenar Modelo", "Ver Pronostico"])

with tab_train:
    st.subheader("Entrenar Modelo de Prediccion")
    model_type = st.selectbox(
        "Tipo de modelo",
        list(MODEL_LABELS.keys()),
        format_func=lambda x: MODEL_LABELS[x],
        key="train_model",
    )

    if st.button("🚀 Entrenar", type="primary"):
        with st.spinner("Entrenando modelo... esto puede tomar unos segundos"):
            result = post(f"/predictions/train?model_type={model_type}")
            if result and result.get("success"):
                st.success("Modelo entrenado exitosamente")
                metrics = result.get("metrics", {})
                c1, c2, c3 = st.columns(3)
                c1.metric("MAE", f"${metrics.get('mae', 0):,.0f}")
                c2.metric("RMSE", f"${metrics.get('rmse', 0):,.0f}")
                mape = metrics.get("mape")
                c3.metric("MAPE", f"{mape:.2f}%" if mape else "N/A")

                actual_vs_pred = result.get("actual_vs_predicted", [])
                if actual_vs_pred:
                    fig = forecast_chart(actual_vs_pred, [], "Actual vs Prediccion (periodo de test)")
                    st.plotly_chart(fig, use_container_width=True)
            elif result:
                st.error(result.get("error", "Error al entrenar el modelo"))
            else:
                st.error("Error de conexion con el servidor")

with tab_forecast:
    st.subheader("Generar Pronostico")
    fc1, fc2 = st.columns(2)
    forecast_model = fc1.selectbox(
        "Modelo",
        list(MODEL_LABELS.keys()),
        format_func=lambda x: MODEL_LABELS[x],
        key="forecast_model",
    )
    months = fc2.slider("Meses a pronosticar", 1, 24, 6)

    if st.button("📈 Generar Pronostico", type="primary"):
        with st.spinner("Generando pronostico..."):
            result = get(f"/predictions/forecast?model_type={forecast_model}&months={months}")
            if result and result.get("success"):
                predictions = result.get("predictions", [])
                if predictions:
                    fig = forecast_chart([], predictions, f"Pronostico {MODEL_LABELS[forecast_model]} — {months} meses")
                    st.plotly_chart(fig, use_container_width=True)

                    import pandas as pd
                    df = pd.DataFrame(predictions)
                    df.columns = ["Periodo", "Prediccion", "Limite Inferior", "Limite Superior"]
                    df["Prediccion"] = df["Prediccion"].apply(lambda x: f"${x:,.0f}")
                    df["Limite Inferior"] = df["Limite Inferior"].apply(lambda x: f"${x:,.0f}")
                    df["Limite Superior"] = df["Limite Superior"].apply(lambda x: f"${x:,.0f}")
                    st.dataframe(df, use_container_width=True, hide_index=True)
                else:
                    st.info("No se generaron predicciones")
            elif result:
                st.error(result.get("error", "Error al generar pronostico"))
            else:
                st.error("No hay modelo entrenado. Entrene primero en la pestaña anterior.")

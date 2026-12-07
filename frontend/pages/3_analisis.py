import streamlit as st

from components.sidebar import render_sidebar
from utils.api import get
from utils.auth import require_auth
from utils.charts import bar_chart, line_chart

require_auth()

st.set_page_config(page_title="Analisis | FinSight AI", page_icon="📈", layout="wide")
render_sidebar()
st.title("📈 Analisis Exploratorio")

tab_stats, tab_season, tab_trend, tab_corr, tab_catmonth = st.tabs([
    "Estadisticas", "Estacionalidad", "Tendencia", "Correlacion", "Categorias/Mes",
])

with tab_stats:
    st.subheader("Estadisticas Descriptivas")
    stat_type = st.selectbox("Tipo de transaccion", ["Todos", "income", "expense"], key="stats_type")
    params = {}
    if stat_type != "Todos":
        params["type"] = stat_type

    stats = get("/analytics/stats", params=params)
    if stats and stats.get("mean") is not None:
        c1, c2, c3 = st.columns(3)
        c1.metric("Media", f"${stats['mean']:,.0f}")
        c2.metric("Mediana", f"${stats['median']:,.0f}")
        c3.metric("Desviacion Std", f"${stats.get('std_dev', 0):,.0f}")

        c4, c5, c6, c7 = st.columns(4)
        c4.metric("Min", f"${stats['min']:,.0f}")
        c5.metric("Q1 (25%)", f"${stats['q25']:,.0f}")
        c6.metric("Q3 (75%)", f"${stats['q75']:,.0f}")
        c7.metric("Max", f"${stats['max']:,.0f}")

        st.metric("Rango Intercuartil (IQR)", f"${stats.get('iqr', 0):,.0f}")
        st.caption(f"Total de transacciones analizadas: {stats['count']}")
    else:
        st.warning("No hay datos suficientes")

with tab_season:
    st.subheader("Analisis de Estacionalidad")
    season = get("/analytics/seasonality")
    if season:
        c1, c2, c3 = st.columns(3)
        c1.metric("Mejor mes", season.get("best_month", "N/A"))
        c2.metric("Peor mes", season.get("worst_month", "N/A"))
        c3.metric("Coef. Variacion", f"{season.get('income_cv', 0):.2f}")

        monthly_data = season.get("monthly_data", [])
        if monthly_data:
            chart_data = [{"month": m["month_name"], "index": m["seasonality_index"]} for m in monthly_data]
            fig = bar_chart(chart_data, "month", "index", "Indice de Estacionalidad Mensual")
            fig.add_hline(y=1.0, line_dash="dash", line_color="red", annotation_text="Promedio")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No hay datos suficientes para analisis de estacionalidad")

with tab_trend:
    st.subheader("Analisis de Tendencia")
    trend_type = st.selectbox("Tipo", ["income", "expense"], key="trend_type")
    trend = get("/analytics/trend", params={"type": trend_type})
    if trend and trend.get("slope") is not None:
        c1, c2, c3 = st.columns(3)
        c1.metric("Pendiente mensual", f"${trend['slope']:,.0f}")
        c2.metric("R²", f"{trend.get('r_squared', 0):.4f}")
        c3.metric("Tendencia", trend.get("trend", "N/A"))

        data_points = trend.get("data_points", [])
        if data_points:
            fig = line_chart(data_points, "period", ["value", "trend_line"], f"Tendencia — {trend_type.title()}")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No hay datos suficientes para analisis de tendencia")

with tab_corr:
    st.subheader("Correlacion Ingresos vs Gastos")
    corr = get("/analytics/correlation")
    if corr and corr.get("correlation") is not None:
        c1, c2 = st.columns(2)
        c1.metric("Coef. Pearson", f"{corr['correlation']:.4f}")
        c2.metric("Interpretacion", corr.get("interpretation", "N/A"))

        points = corr.get("data_points", [])
        if points:
            import plotly.graph_objects as go
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[p["income"] for p in points],
                y=[p["expense"] for p in points],
                mode="markers+text",
                text=[p.get("period", "") for p in points],
                textposition="top center",
                marker=dict(size=8, color="#2563EB"),
            ))
            fig.update_layout(
                title="Ingresos vs Gastos (mensual)",
                xaxis_title="Ingresos", yaxis_title="Gastos",
                template="plotly_white", height=400,
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No hay datos suficientes para analisis de correlacion")

with tab_catmonth:
    st.subheader("Desglose Categorias por Mes")
    cm_type = st.selectbox("Tipo", ["expense", "income"], key="catmonth_type")
    catmonth = get("/analytics/category-monthly", params={"type": cm_type})
    if catmonth:
        import pandas as pd
        df = pd.DataFrame(catmonth)
        if not df.empty:
            pivot = df.pivot_table(index="category", columns="period", values="total", fill_value=0)
            st.dataframe(pivot.style.format("${:,.0f}"), use_container_width=True)
        else:
            st.info("Sin datos")
    else:
        st.warning("No hay datos")

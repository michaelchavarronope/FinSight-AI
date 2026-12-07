import streamlit as st

from components.sidebar import render_sidebar
from utils.api import get
from utils.auth import require_auth
from utils.charts import bar_chart, line_chart

require_auth()

st.set_page_config(page_title="Liquidez | FinSight AI", page_icon="💰", layout="wide")
render_sidebar()
st.title("💰 Liquidez y Riesgo")

tab_liquidity, tab_risk = st.tabs(["Flujo de Caja", "Indicadores de Riesgo"])

with tab_liquidity:
    st.subheader("Reporte de Liquidez")
    report = get("/liquidity/report")
    if report:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Efectivo Acumulado", f"${float(report['current_cash']):,.0f}")
        c2.metric("Ingreso Mensual Prom.", f"${float(report['avg_monthly_income']):,.0f}")
        c3.metric("Gasto Mensual Prom.", f"${float(report['avg_monthly_expense']):,.0f}")
        c4.metric("Neto Mensual Prom.", f"${float(report['avg_monthly_net']):,.0f}")

        if report.get("months_runway"):
            st.warning(f"⏳ Runway estimado: {report['months_runway']} meses (tendencia negativa)")

        history = report.get("cashflow_history", [])
        if history:
            for h in history:
                for k in ("income", "expenses", "net", "cumulative"):
                    if k in h:
                        h[k] = float(h[k])
            st.divider()
            fig = line_chart(history, "period", ["income", "expenses", "net"], "Flujo de Caja Mensual", "Monto ($)")
            st.plotly_chart(fig, use_container_width=True)

            fig2 = line_chart(history, "period", "cumulative", "Efectivo Acumulado", "Monto ($)")
            st.plotly_chart(fig2, use_container_width=True)
    else:
        st.error("Error al cargar reporte de liquidez")

with tab_risk:
    st.subheader("Indicadores de Riesgo Financiero")
    risk = get("/liquidity/risk")
    if risk:
        level = risk["risk_level"]
        level_colors = {"bajo": "🟢", "medio": "🟡", "alto": "🔴"}
        st.markdown(f"### Nivel de Riesgo: {level_colors.get(level, '')} {level.upper()}")

        c1, c2, c3 = st.columns(3)
        c1.metric("Volatilidad Ingresos", f"{risk['income_volatility']:.1f}%")
        c2.metric("Volatilidad Gastos", f"{risk['expense_volatility']:.1f}%")
        c3.metric("Concentracion Gastos", f"{risk['expense_concentration']:.1f}%")

        c4, c5, c6 = st.columns(3)
        c4.metric("Top Gasto", risk["top_expense_category"])
        c5.metric("% del Top", f"{risk['top_expense_pct']:.1f}%")
        c6.metric("Meses en Deficit", f"{risk['deficit_months']}/{risk['total_months']}")

        if risk.get("risk_factors"):
            st.divider()
            st.subheader("Factores de Riesgo Identificados")
            for factor in risk["risk_factors"]:
                st.warning(f"⚠️ {factor}")
        else:
            st.success("✅ No se identificaron factores de riesgo significativos")
    else:
        st.error("Error al cargar indicadores de riesgo")

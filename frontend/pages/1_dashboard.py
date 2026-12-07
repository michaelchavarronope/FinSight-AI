import streamlit as st

from components.sidebar import render_sidebar
from utils.api import get
from utils.auth import require_auth
from utils.charts import line_chart, pie_chart

require_auth()

st.set_page_config(page_title="Dashboard | FinSight AI", page_icon="📊", layout="wide")
render_sidebar()

st.title("📊 Dashboard")

data = get("/dashboard/summary")
if not data:
    st.error("Error al cargar el dashboard")
    st.stop()

kpis = data["kpis"]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Ingresos Totales", f"${kpis['total_income']:,.0f}")
c2.metric("Gastos Totales", f"${kpis['total_expense']:,.0f}")
c3.metric("Utilidad Neta", f"${kpis['net_profit']:,.0f}")
c4.metric("Margen", f"{kpis['profit_margin']:.1f}%")

c5, c6 = st.columns(2)
c5.metric("🔔 Alertas sin leer", data["alert_count"])
c6.metric("⚠️ Anomalias sin revisar", data["anomaly_count"])

st.divider()

col_left, col_right = st.columns(2)

with col_left:
    monthly = data["monthly_evolution"]
    if monthly:
        fig = line_chart(monthly, "period", ["income", "expense"], "Evolucion Mensual", "Monto ($)")
        st.plotly_chart(fig, use_container_width=True)

with col_right:
    expenses = data["top_expenses"]
    if expenses:
        fig = pie_chart(
            [e["category"] for e in expenses],
            [e["total"] for e in expenses],
            "Top 5 Gastos por Categoria",
        )
        st.plotly_chart(fig, use_container_width=True)

if data.get("variation"):
    v = data["variation"]
    st.subheader("Variacion vs Periodo Anterior")
    vc1, vc2, vc3 = st.columns(3)
    curr = v.get("current_period", {})
    prev = v.get("previous_period", {})
    vc1.metric("Ingresos", f"${curr.get('income', 0):,.0f}", f"{v.get('income_variation_pct', 0):.1f}%" if v.get('income_variation_pct') is not None else "N/A")
    vc2.metric("Gastos", f"${curr.get('expense', 0):,.0f}", f"{v.get('expense_variation_pct', 0):.1f}%" if v.get('expense_variation_pct') is not None else "N/A", delta_color="inverse")
    curr_net = curr.get('income', 0) - curr.get('expense', 0)
    vc3.metric("Utilidad Neta", f"${curr_net:,.0f}")

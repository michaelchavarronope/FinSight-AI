import re
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.services import analytics_service, exploratory_service
from app.services.dashboard_service import get_dashboard_summary
from app.services.liquidity_service import get_liquidity_report, get_risk_indicators

INTENTS = [
    {
        "name": "expenses_by_category",
        "keywords": ["categoria", "categoría", "donde gasto", "dónde gasto", "mas gasto", "más gasto", "top gasto", "desglose"],
        "handler": "_handle_expenses_by_category",
    },
    {
        "name": "trend",
        "keywords": ["tendencia", "crecimiento", "subiendo", "bajando", "trend"],
        "handler": "_handle_trend",
    },
    {
        "name": "seasonality",
        "keywords": ["estacional", "mejor mes", "peor mes", "temporada", "estacionalidad"],
        "handler": "_handle_seasonality",
    },
    {
        "name": "correlation",
        "keywords": ["correlacion", "correlación", "relacion ingreso", "relación ingreso"],
        "handler": "_handle_correlation",
    },
    {
        "name": "anomalies",
        "keywords": ["anomal", "irregul", "sospech", "raro", "extraño"],
        "handler": "_handle_anomalies",
    },
    {
        "name": "forecast",
        "keywords": ["prediccion", "predicción", "pronostico", "pronóstico", "futuro", "proyeccion", "proyección"],
        "handler": "_handle_forecast",
    },
    {
        "name": "liquidity",
        "keywords": ["liquidez", "efectivo", "cash", "flujo de caja", "runway"],
        "handler": "_handle_liquidity",
    },
    {
        "name": "risk",
        "keywords": ["riesgo", "volatilidad", "deficit", "déficit", "concentracion", "concentración"],
        "handler": "_handle_risk",
    },
    {
        "name": "dashboard",
        "keywords": ["resumen", "dashboard", "general", "panorama", "como va", "cómo va", "estado"],
        "handler": "_handle_dashboard",
    },
    {
        "name": "kpis",
        "keywords": ["ingreso", "gasto", "utilidad", "margen", "ganancia", "kpi", "totales"],
        "handler": "_handle_kpis",
    },
]


def _detect_intent(message: str) -> dict | None:
    msg = message.lower().strip()
    for intent in INTENTS:
        for kw in intent["keywords"]:
            if kw in msg:
                return intent
    return None


def _fmt(value: float, prefix: str = "$") -> str:
    if abs(value) >= 1_000_000:
        return f"{prefix}{value / 1_000_000:,.1f}M"
    if abs(value) >= 1_000:
        return f"{prefix}{value / 1_000:,.1f}K"
    return f"{prefix}{value:,.0f}"


async def _handle_dashboard(db: AsyncSession, company_id: uuid.UUID, msg: str) -> dict:
    data = await get_dashboard_summary(db, company_id)
    k = data["kpis"]
    lines = [
        "📊 **Resumen General**",
        f"• Ingresos totales: {_fmt(k['total_income'])}",
        f"• Gastos totales: {_fmt(k['total_expense'])}",
        f"• Utilidad neta: {_fmt(k['net_profit'])}",
        f"• Margen de ganancia: {k['profit_margin']:.1f}%",
        f"• Transacciones: {k['transaction_count']}",
        f"• Alertas sin leer: {data['alert_count']}",
        f"• Anomalias sin revisar: {data['anomaly_count']}",
    ]
    return {"answer": "\n".join(lines), "intent": "dashboard", "data": data}


async def _handle_kpis(db: AsyncSession, company_id: uuid.UUID, msg: str) -> dict:
    k = await analytics_service.get_summary_kpis(db, company_id)
    lines = [
        "💰 **Indicadores Financieros Clave**",
        f"• Ingresos totales: {_fmt(k['total_income'])}",
        f"• Gastos totales: {_fmt(k['total_expense'])}",
        f"• Utilidad neta: {_fmt(k['net_profit'])}",
        f"• Margen: {k['profit_margin']:.1f}%",
        f"• Flujo de caja: {_fmt(k['cash_flow'])}",
    ]
    if k['profit_margin'] > 20:
        lines.append("\n✅ El margen de ganancia es saludable (>20%).")
    elif k['profit_margin'] > 10:
        lines.append("\n⚠️ El margen es aceptable pero podria mejorar (10-20%).")
    else:
        lines.append("\n🔴 El margen es bajo (<10%). Revisar estructura de costos.")
    return {"answer": "\n".join(lines), "intent": "kpis", "data": k}


async def _handle_expenses_by_category(db: AsyncSession, company_id: uuid.UUID, msg: str) -> dict:
    cats = await analytics_service.get_expense_by_category(db, company_id)
    lines = ["📂 **Top Gastos por Categoria**"]
    for i, c in enumerate(cats[:7], 1):
        lines.append(f"{i}. {c['category']}: {_fmt(c['total'])} ({c['percentage']:.1f}%)")
    if cats:
        top = cats[0]
        if top['percentage'] > 40:
            lines.append(f"\n⚠️ Alta concentracion: '{top['category']}' representa {top['percentage']:.1f}% del gasto total.")
    return {"answer": "\n".join(lines), "intent": "expenses_by_category", "data": {"categories": cats[:7]}}


async def _handle_trend(db: AsyncSession, company_id: uuid.UUID, msg: str) -> dict:
    tx_type = "expense" if any(w in msg.lower() for w in ["gasto", "expense"]) else "income"
    label = "gastos" if tx_type == "expense" else "ingresos"
    trend = await exploratory_service.get_trend_analysis(db, company_id, tx_type)
    lines = [f"📈 **Tendencia de {label.title()}**"]
    if trend.get("slope") is not None:
        lines.append(f"• Tendencia: {trend['trend']}")
        lines.append(f"• Pendiente mensual: {_fmt(trend['slope'])}")
        if trend.get("monthly_growth_pct"):
            lines.append(f"• Crecimiento mensual: {trend['monthly_growth_pct']:.2f}%")
        lines.append(f"• R²: {trend.get('r_squared', 0):.4f}")
    elif trend.get("message"):
        lines.append(trend["message"])
    return {"answer": "\n".join(lines), "intent": "trend", "data": trend}


async def _handle_seasonality(db: AsyncSession, company_id: uuid.UUID, msg: str) -> dict:
    s = await exploratory_service.get_seasonality_analysis(db, company_id)
    lines = ["🗓️ **Analisis de Estacionalidad**"]
    if s.get("best_month"):
        lines.append(f"• Mejor mes: {s['best_month']}")
        lines.append(f"• Peor mes: {s['worst_month']}")
        lines.append(f"• Coeficiente de variacion: {s['income_cv']:.2f}")
        if s['income_cv'] > 0.3:
            lines.append("\n⚠️ Alta variabilidad estacional. Considere planificar reservas para meses bajos.")
        else:
            lines.append("\n✅ Ingresos relativamente estables a lo largo del año.")
    return {"answer": "\n".join(lines), "intent": "seasonality", "data": s}


async def _handle_anomalies(db: AsyncSession, company_id: uuid.UUID, msg: str) -> dict:
    from sqlalchemy import func, select
    from app.models.detected_anomaly import DetectedAnomaly
    count = await db.execute(
        select(func.count(DetectedAnomaly.id)).where(DetectedAnomaly.company_id == company_id)
    )
    total = count.scalar() or 0
    unreviewed = await db.execute(
        select(func.count(DetectedAnomaly.id)).where(
            DetectedAnomaly.company_id == company_id,
            DetectedAnomaly.is_reviewed == False,
        )
    )
    unreview = unreviewed.scalar() or 0
    lines = [
        "⚠️ **Anomalias Detectadas**",
        f"• Total de anomalias: {total}",
        f"• Sin revisar: {unreview}",
    ]
    if total == 0:
        lines.append("\nNo se han ejecutado detecciones. Ve a la seccion de Anomalias para analizar tus transacciones.")
    elif unreview > 0:
        lines.append(f"\n🔍 Tienes {unreview} anomalias pendientes de revision.")
    else:
        lines.append("\n✅ Todas las anomalias han sido revisadas.")
    return {"answer": "\n".join(lines), "intent": "anomalies", "data": {"total": total, "unreviewed": unreview}}


async def _handle_liquidity(db: AsyncSession, company_id: uuid.UUID, msg: str) -> dict:
    report = await get_liquidity_report(db, company_id)
    lines = [
        "💵 **Reporte de Liquidez**",
        f"• Efectivo acumulado: {_fmt(float(report['current_cash']))}",
        f"• Ingreso mensual promedio: {_fmt(float(report['avg_monthly_income']))}",
        f"• Gasto mensual promedio: {_fmt(float(report['avg_monthly_expense']))}",
        f"• Neto mensual promedio: {_fmt(float(report['avg_monthly_net']))}",
    ]
    if report.get("months_runway"):
        lines.append(f"\n⏳ Runway estimado: {report['months_runway']} meses.")
        lines.append("⚠️ La tendencia de flujo de caja es negativa.")
    else:
        lines.append("\n✅ El flujo de caja neto es positivo.")
    return {"answer": "\n".join(lines), "intent": "liquidity"}


async def _handle_risk(db: AsyncSession, company_id: uuid.UUID, msg: str) -> dict:
    risk = await get_risk_indicators(db, company_id)
    level_emoji = {"bajo": "🟢", "medio": "🟡", "alto": "🔴"}
    lines = [
        f"🛡️ **Indicadores de Riesgo — Nivel: {level_emoji.get(risk['risk_level'], '')} {risk['risk_level'].upper()}**",
        f"• Volatilidad ingresos: {risk['income_volatility']:.1f}%",
        f"• Volatilidad gastos: {risk['expense_volatility']:.1f}%",
        f"• Concentracion de gastos: {risk['expense_concentration']:.1f}%",
        f"• Mayor categoria de gasto: {risk['top_expense_category']} ({risk['top_expense_pct']:.1f}%)",
        f"• Meses en deficit: {risk['deficit_months']}/{risk['total_months']}",
    ]
    if risk["risk_factors"]:
        lines.append("\n**Factores de riesgo:**")
        for f in risk["risk_factors"]:
            lines.append(f"  ⚠️ {f}")
    else:
        lines.append("\n✅ No se identificaron factores de riesgo significativos.")
    return {"answer": "\n".join(lines), "intent": "risk", "data": risk}


async def _handle_correlation(db: AsyncSession, company_id: uuid.UUID, msg: str) -> dict:
    corr = await exploratory_service.get_income_expense_correlation(db, company_id)
    lines = ["📊 **Correlacion Ingresos vs Gastos**"]
    if corr.get("correlation") is not None:
        lines.append(f"• Coeficiente de Pearson: {corr['correlation']:.4f}")
        lines.append(f"• Interpretacion: {corr.get('interpretation', 'N/A')}")
    elif corr.get("message"):
        lines.append(corr["message"])
    return {"answer": "\n".join(lines), "intent": "correlation", "data": corr}


async def _handle_forecast(db: AsyncSession, company_id: uuid.UUID, msg: str) -> dict:
    from sqlalchemy import select
    from app.models.model_evaluation import ModelEvaluation
    result = await db.execute(
        select(ModelEvaluation)
        .where(ModelEvaluation.company_id == company_id)
        .order_by(ModelEvaluation.created_at.desc())
        .limit(3)
    )
    evals = result.scalars().all()
    if not evals:
        return {
            "answer": "🔮 **Predicciones**\n\nNo hay modelos entrenados aun. Ve a la seccion de Predicciones para entrenar un modelo de ingresos, gastos o flujo de caja.",
            "intent": "forecast",
        }
    lines = ["🔮 **Modelos Entrenados**"]
    for e in evals:
        lines.append(f"• {e.model_type}: MAE={_fmt(float(e.mae))}, MAPE={float(e.mape):.1f}%" if e.mape else f"• {e.model_type}: MAE={_fmt(float(e.mae))}")
    lines.append("\nVe a la seccion de Predicciones para generar pronosticos.")
    return {"answer": "\n".join(lines), "intent": "forecast"}


HANDLERS = {
    "_handle_dashboard": _handle_dashboard,
    "_handle_kpis": _handle_kpis,
    "_handle_expenses_by_category": _handle_expenses_by_category,
    "_handle_trend": _handle_trend,
    "_handle_seasonality": _handle_seasonality,
    "_handle_anomalies": _handle_anomalies,
    "_handle_liquidity": _handle_liquidity,
    "_handle_risk": _handle_risk,
    "_handle_correlation": _handle_correlation,
    "_handle_forecast": _handle_forecast,
}

HELP_TEXT = """🤖 **Asistente FinSight AI**

Puedo ayudarte con:
• **Resumen general** — "¿Como va mi empresa?"
• **KPIs** — "¿Cuales son mis ingresos y gastos?"
• **Gastos por categoria** — "¿Donde gasto mas?"
• **Tendencias** — "¿Como es la tendencia de ingresos?"
• **Estacionalidad** — "¿Cual es mi mejor mes?"
• **Anomalias** — "¿Hay transacciones sospechosas?"
• **Liquidez** — "¿Cuanto efectivo tengo?"
• **Riesgo** — "¿Cual es mi nivel de riesgo?"
• **Correlacion** — "¿Que relacion hay entre ingresos y gastos?"
• **Predicciones** — "¿Que modelos tengo entrenados?"

Escribe tu pregunta en lenguaje natural."""


async def process_query(db: AsyncSession, company_id: uuid.UUID, message: str) -> dict:
    msg = message.strip()
    if not msg:
        return {"answer": HELP_TEXT, "intent": "help"}

    if any(w in msg.lower() for w in ["ayuda", "help", "que puedes", "qué puedes", "como funciona", "cómo funciona"]):
        return {"answer": HELP_TEXT, "intent": "help"}

    intent = _detect_intent(msg)
    if intent:
        handler = HANDLERS.get(intent["handler"])
        if handler:
            return await handler(db, company_id, msg)

    return {
        "answer": f"🤔 No entendi tu pregunta: *\"{msg}\"*\n\n{HELP_TEXT}",
        "intent": "unknown",
    }

import uuid
from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.detected_anomaly import DetectedAnomaly
from app.models.financial_alert import FinancialAlert
from app.services import analytics_service


async def get_dashboard_summary(db: AsyncSession, company_id: uuid.UUID) -> dict:
    kpis = await analytics_service.get_summary_kpis(db, company_id)
    monthly = await analytics_service.get_monthly_evolution(db, company_id)
    top_expenses = await analytics_service.get_expense_by_category(db, company_id)
    top_income = await analytics_service.get_top_income_sources(db, company_id, limit=5)

    variation = None
    if len(monthly) >= 2:
        last = monthly[-1]
        prev = monthly[-2]
        try:
            current_from = date.fromisoformat(last["period"] + "-01")
            if current_from.month == 12:
                current_to = current_from.replace(year=current_from.year + 1, month=1, day=1) - timedelta(days=1)
            else:
                current_to = current_from.replace(month=current_from.month + 1, day=1) - timedelta(days=1)
            previous_from = date.fromisoformat(prev["period"] + "-01")
            if previous_from.month == 12:
                previous_to = previous_from.replace(year=previous_from.year + 1, month=1, day=1) - timedelta(days=1)
            else:
                previous_to = previous_from.replace(month=previous_from.month + 1, day=1) - timedelta(days=1)
            variation = await analytics_service.get_period_variation(
                db, company_id, current_from, current_to, previous_from, previous_to
            )
        except Exception:
            pass

    alert_count_result = await db.execute(
        select(func.count(FinancialAlert.id)).where(
            FinancialAlert.company_id == company_id,
            FinancialAlert.is_read == False,
        )
    )
    alert_count = alert_count_result.scalar() or 0

    anomaly_count_result = await db.execute(
        select(func.count(DetectedAnomaly.id)).where(
            DetectedAnomaly.company_id == company_id,
            DetectedAnomaly.is_reviewed == False,
        )
    )
    anomaly_count = anomaly_count_result.scalar() or 0

    return {
        "kpis": kpis,
        "variation": variation,
        "monthly_evolution": monthly,
        "top_expenses": top_expenses[:5],
        "top_income": top_income,
        "alert_count": alert_count,
        "anomaly_count": anomaly_count,
    }

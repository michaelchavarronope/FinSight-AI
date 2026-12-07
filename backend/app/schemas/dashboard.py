from pydantic import BaseModel

from app.schemas.analytics import (
    CategoryBreakdownItem,
    KPISummary,
    MonthlyEvolutionItem,
    PeriodVariation,
)


class DashboardSummary(BaseModel):
    kpis: KPISummary
    variation: PeriodVariation | None
    monthly_evolution: list[MonthlyEvolutionItem]
    top_expenses: list[CategoryBreakdownItem]
    top_income: list[CategoryBreakdownItem]
    alert_count: int
    anomaly_count: int

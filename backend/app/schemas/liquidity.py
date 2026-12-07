from decimal import Decimal

from pydantic import BaseModel


class CashFlowItem(BaseModel):
    period: str
    income: Decimal
    expenses: Decimal
    net: Decimal
    cumulative: Decimal


class LiquidityReport(BaseModel):
    current_cash: Decimal
    avg_monthly_income: Decimal
    avg_monthly_expense: Decimal
    avg_monthly_net: Decimal
    months_runway: float | None
    cashflow_history: list[CashFlowItem]


class RiskIndicators(BaseModel):
    expense_concentration: float
    income_volatility: float
    expense_volatility: float
    top_expense_category: str
    top_expense_pct: float
    deficit_months: int
    total_months: int
    risk_level: str
    risk_factors: list[str]

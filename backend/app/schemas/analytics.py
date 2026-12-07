from pydantic import BaseModel


class KPISummary(BaseModel):
    total_income: float
    total_expense: float
    net_profit: float
    profit_margin: float
    cash_flow: float
    transaction_count: int


class PeriodTotals(BaseModel):
    income: float
    expense: float


class PeriodVariation(BaseModel):
    income_variation_pct: float | None
    expense_variation_pct: float | None
    current_period: PeriodTotals
    previous_period: PeriodTotals


class MonthlyEvolutionItem(BaseModel):
    year: int
    month: int
    period: str
    income: float
    expense: float
    net: float
    transaction_count: int
    income_change_pct: float | None = None
    expense_change_pct: float | None = None


class CategoryBreakdownItem(BaseModel):
    category: str
    total: float
    percentage: float
    transaction_count: int


class DescriptiveStats(BaseModel):
    count: int
    mean: float | None = None
    median: float | None = None
    std_dev: float | None = None
    min: float | None = None
    max: float | None = None
    q25: float | None = None
    q75: float | None = None
    iqr: float | None = None
    total: float | None = None
    message: str | None = None


class TrendDataPoint(BaseModel):
    period: str
    value: float
    trend_line: float
    moving_avg_3m: float | None


class TrendAnalysis(BaseModel):
    type: str | None = None
    trend: str
    slope: float | None = None
    monthly_growth_pct: float | None = None
    r_squared: float | None = None
    data_points: list[TrendDataPoint] | None = None
    message: str | None = None


class CorrelationDataPoint(BaseModel):
    period: str
    income: float
    expense: float


class CorrelationAnalysis(BaseModel):
    correlation: float | None
    interpretation: str | None = None
    data_points: list[CorrelationDataPoint] | None = None
    message: str | None = None


class SeasonalityMonth(BaseModel):
    month: int
    month_name: str
    income: float
    expense: float
    net: float
    seasonality_index: float


class SeasonalityAnalysis(BaseModel):
    monthly_data: list[SeasonalityMonth]
    best_month: str | None
    worst_month: str | None
    income_std_dev: float
    income_cv: float


class CategoryMonthlyItem(BaseModel):
    period: str
    category: str
    total: float

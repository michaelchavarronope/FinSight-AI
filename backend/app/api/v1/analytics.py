from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.analytics import (
    CategoryBreakdownItem,
    CategoryMonthlyItem,
    CorrelationAnalysis,
    DescriptiveStats,
    KPISummary,
    MonthlyEvolutionItem,
    PeriodVariation,
    SeasonalityAnalysis,
    TrendAnalysis,
)
from app.services import analytics_service, exploratory_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/kpis", response_model=KPISummary)
async def summary_kpis(
    date_from: date | None = None,
    date_to: date | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await analytics_service.get_summary_kpis(db, current_user.company_id, date_from, date_to)


@router.get("/variation", response_model=PeriodVariation)
async def period_variation(
    current_from: date = Query(...),
    current_to: date = Query(...),
    previous_from: date = Query(...),
    previous_to: date = Query(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await analytics_service.get_period_variation(
        db, current_user.company_id, current_from, current_to, previous_from, previous_to
    )


@router.get("/monthly", response_model=list[MonthlyEvolutionItem])
async def monthly_evolution(
    date_from: date | None = None,
    date_to: date | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await analytics_service.get_monthly_evolution(db, current_user.company_id, date_from, date_to)


@router.get("/expenses-by-category", response_model=list[CategoryBreakdownItem])
async def expenses_by_category(
    date_from: date | None = None,
    date_to: date | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await analytics_service.get_expense_by_category(db, current_user.company_id, date_from, date_to)


@router.get("/top-income", response_model=list[CategoryBreakdownItem])
async def top_income_sources(
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await analytics_service.get_top_income_sources(db, current_user.company_id, date_from, date_to, limit)


@router.get("/stats", response_model=DescriptiveStats)
async def descriptive_stats(
    type: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await exploratory_service.get_descriptive_stats(db, current_user.company_id, type, date_from, date_to)


@router.get("/seasonality", response_model=SeasonalityAnalysis)
async def seasonality_analysis(
    date_from: date | None = None,
    date_to: date | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await exploratory_service.get_seasonality_analysis(db, current_user.company_id, date_from, date_to)


@router.get("/trend", response_model=TrendAnalysis)
async def trend_analysis(
    type: str = Query("income", pattern="^(income|expense)$"),
    date_from: date | None = None,
    date_to: date | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await exploratory_service.get_trend_analysis(db, current_user.company_id, type, date_from, date_to)


@router.get("/correlation", response_model=CorrelationAnalysis)
async def correlation_analysis(
    date_from: date | None = None,
    date_to: date | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await exploratory_service.get_income_expense_correlation(db, current_user.company_id, date_from, date_to)


@router.get("/category-monthly", response_model=list[CategoryMonthlyItem])
async def category_monthly_breakdown(
    type: str = Query("expense", pattern="^(income|expense)$"),
    date_from: date | None = None,
    date_to: date | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await exploratory_service.get_category_monthly_breakdown(
        db, current_user.company_id, type, date_from, date_to
    )

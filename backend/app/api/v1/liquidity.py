from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.liquidity import LiquidityReport, RiskIndicators
from app.services.liquidity_service import get_liquidity_report, get_risk_indicators

router = APIRouter(prefix="/liquidity", tags=["liquidity"])


@router.get("/report", response_model=LiquidityReport)
async def liquidity_report(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await get_liquidity_report(db, current_user.company_id)


@router.get("/risk", response_model=RiskIndicators)
async def risk_indicators(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await get_risk_indicators(db, current_user.company_id)

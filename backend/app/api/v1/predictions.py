from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.predictions import PredictResponse, TrainResponse
from app.services.ml_service import get_predictions, train_forecast_model

router = APIRouter(prefix="/predictions", tags=["predictions"])

VALID_TYPES = ("income_forecast", "expense_forecast", "cashflow")


@router.post("/train", response_model=TrainResponse)
async def train_model(
    model_type: str = Query(..., pattern="^(income_forecast|expense_forecast|cashflow)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await train_forecast_model(db, current_user.company_id, model_type)


@router.get("/forecast", response_model=PredictResponse)
async def forecast(
    model_type: str = Query(..., pattern="^(income_forecast|expense_forecast|cashflow)$"),
    months: int = Query(6, ge=1, le=24),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await get_predictions(db, current_user.company_id, model_type, months)

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.financial_alert import FinancialAlert
from app.models.user import User
from app.schemas.alerts import AlertOut, AlertUpdate

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("/", response_model=list[AlertOut])
async def list_alerts(
    is_read: bool | None = None,
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(FinancialAlert).where(
        FinancialAlert.company_id == current_user.company_id
    )
    if is_read is not None:
        q = q.where(FinancialAlert.is_read == is_read)
    q = q.order_by(FinancialAlert.created_at.desc()).limit(limit)
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/count")
async def alert_count(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(func.count(FinancialAlert.id)).where(
            FinancialAlert.company_id == current_user.company_id,
            FinancialAlert.is_read == False,
        )
    )
    return {"unread": result.scalar()}


@router.put("/{alert_id}", response_model=AlertOut)
async def update_alert(
    alert_id: uuid.UUID,
    data: AlertUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(FinancialAlert).where(
            FinancialAlert.id == alert_id,
            FinancialAlert.company_id == current_user.company_id,
        )
    )
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="Alerta no encontrada")
    alert.is_read = data.is_read
    await db.flush()
    await db.refresh(alert)
    return alert


@router.post("/mark-all-read", status_code=204)
async def mark_all_read(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await db.execute(
        update(FinancialAlert)
        .where(
            FinancialAlert.company_id == current_user.company_id,
            FinancialAlert.is_read == False,
        )
        .values(is_read=True)
    )

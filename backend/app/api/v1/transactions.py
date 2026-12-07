from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.financial_category import FinancialCategory
from app.models.financial_transaction import FinancialTransaction
from app.models.user import User
from app.schemas.transactions import TransactionListResponse, TransactionOut

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("/", response_model=TransactionListResponse)
async def list_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    type: str | None = None,
    category: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    base_query = select(FinancialTransaction).where(
        FinancialTransaction.company_id == current_user.company_id
    )

    if type:
        base_query = base_query.where(FinancialTransaction.type == type)
    if date_from:
        base_query = base_query.where(FinancialTransaction.date >= date_from)
    if date_to:
        base_query = base_query.where(FinancialTransaction.date <= date_to)
    if category:
        base_query = base_query.join(FinancialCategory).where(FinancialCategory.name == category)

    count_result = await db.execute(select(func.count()).select_from(base_query.subquery()))
    total = count_result.scalar()

    query = (
        base_query
        .options(selectinload(FinancialTransaction.category))
        .order_by(FinancialTransaction.date.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(query)
    transactions = result.scalars().all()

    items = [
        TransactionOut(
            id=t.id,
            date=t.date,
            type=t.type.value,
            category_name=t.category.name if t.category else None,
            amount=t.amount,
            description=t.description,
            reference=t.reference,
            created_at=t.created_at,
        )
        for t in transactions
    ]

    return TransactionListResponse(total=total, page=page, page_size=page_size, items=items)

import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import case, extract, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.financial_category import FinancialCategory
from app.models.financial_transaction import FinancialTransaction, TransactionType


async def get_summary_kpis(
    db: AsyncSession,
    company_id: uuid.UUID,
    date_from: date | None = None,
    date_to: date | None = None,
) -> dict:
    base = select(FinancialTransaction).where(FinancialTransaction.company_id == company_id)
    if date_from:
        base = base.where(FinancialTransaction.date >= date_from)
    if date_to:
        base = base.where(FinancialTransaction.date <= date_to)

    result = await db.execute(
        select(
            func.coalesce(func.sum(case(
                (FinancialTransaction.type == TransactionType.INCOME, FinancialTransaction.amount),
                else_=Decimal(0),
            )), Decimal(0)).label("total_income"),
            func.coalesce(func.sum(case(
                (FinancialTransaction.type == TransactionType.EXPENSE, FinancialTransaction.amount),
                else_=Decimal(0),
            )), Decimal(0)).label("total_expense"),
            func.count().label("transaction_count"),
        ).where(
            FinancialTransaction.company_id == company_id,
            FinancialTransaction.date >= date_from if date_from else True,
            FinancialTransaction.date <= date_to if date_to else True,
        )
    )
    row = result.one()
    total_income = row.total_income
    total_expense = row.total_expense
    net_profit = total_income - total_expense
    margin = (net_profit / total_income * 100) if total_income > 0 else Decimal(0)

    return {
        "total_income": float(total_income),
        "total_expense": float(total_expense),
        "net_profit": float(net_profit),
        "profit_margin": round(float(margin), 2),
        "cash_flow": float(net_profit),
        "transaction_count": row.transaction_count,
    }


async def get_period_variation(
    db: AsyncSession,
    company_id: uuid.UUID,
    current_from: date,
    current_to: date,
    previous_from: date,
    previous_to: date,
) -> dict:
    async def _period_totals(d_from: date, d_to: date) -> tuple[Decimal, Decimal]:
        result = await db.execute(
            select(
                func.coalesce(func.sum(case(
                    (FinancialTransaction.type == TransactionType.INCOME, FinancialTransaction.amount),
                    else_=Decimal(0),
                )), Decimal(0)),
                func.coalesce(func.sum(case(
                    (FinancialTransaction.type == TransactionType.EXPENSE, FinancialTransaction.amount),
                    else_=Decimal(0),
                )), Decimal(0)),
            ).where(
                FinancialTransaction.company_id == company_id,
                FinancialTransaction.date >= d_from,
                FinancialTransaction.date <= d_to,
            )
        )
        return result.one()

    curr_income, curr_expense = await _period_totals(current_from, current_to)
    prev_income, prev_expense = await _period_totals(previous_from, previous_to)

    def _pct(curr: Decimal, prev: Decimal) -> float | None:
        if prev == 0:
            return None
        return round(float((curr - prev) / prev * 100), 2)

    return {
        "income_variation_pct": _pct(curr_income, prev_income),
        "expense_variation_pct": _pct(curr_expense, prev_expense),
        "current_period": {"income": float(curr_income), "expense": float(curr_expense)},
        "previous_period": {"income": float(prev_income), "expense": float(prev_expense)},
    }


async def get_monthly_evolution(
    db: AsyncSession,
    company_id: uuid.UUID,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[dict]:
    query = (
        select(
            extract("year", FinancialTransaction.date).label("year"),
            extract("month", FinancialTransaction.date).label("month"),
            func.coalesce(func.sum(case(
                (FinancialTransaction.type == TransactionType.INCOME, FinancialTransaction.amount),
                else_=Decimal(0),
            )), Decimal(0)).label("income"),
            func.coalesce(func.sum(case(
                (FinancialTransaction.type == TransactionType.EXPENSE, FinancialTransaction.amount),
                else_=Decimal(0),
            )), Decimal(0)).label("expense"),
            func.count().label("count"),
        )
        .where(FinancialTransaction.company_id == company_id)
        .group_by("year", "month")
        .order_by("year", "month")
    )
    if date_from:
        query = query.where(FinancialTransaction.date >= date_from)
    if date_to:
        query = query.where(FinancialTransaction.date <= date_to)

    result = await db.execute(query)
    rows = result.all()

    evolution = []
    for r in rows:
        income = float(r.income)
        expense = float(r.expense)
        evolution.append({
            "year": int(r.year),
            "month": int(r.month),
            "period": f"{int(r.year)}-{int(r.month):02d}",
            "income": income,
            "expense": expense,
            "net": round(income - expense, 2),
            "transaction_count": r.count,
        })

    for i in range(1, len(evolution)):
        prev_income = evolution[i - 1]["income"]
        prev_expense = evolution[i - 1]["expense"]
        if prev_income > 0:
            evolution[i]["income_change_pct"] = round(
                (evolution[i]["income"] - prev_income) / prev_income * 100, 2
            )
        if prev_expense > 0:
            evolution[i]["expense_change_pct"] = round(
                (evolution[i]["expense"] - prev_expense) / prev_expense * 100, 2
            )

    return evolution


async def get_expense_by_category(
    db: AsyncSession,
    company_id: uuid.UUID,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[dict]:
    query = (
        select(
            FinancialCategory.name,
            func.sum(FinancialTransaction.amount).label("total"),
            func.count().label("count"),
        )
        .join(FinancialCategory, FinancialTransaction.category_id == FinancialCategory.id)
        .where(
            FinancialTransaction.company_id == company_id,
            FinancialTransaction.type == TransactionType.EXPENSE,
        )
        .group_by(FinancialCategory.name)
        .order_by(func.sum(FinancialTransaction.amount).desc())
    )
    if date_from:
        query = query.where(FinancialTransaction.date >= date_from)
    if date_to:
        query = query.where(FinancialTransaction.date <= date_to)

    result = await db.execute(query)
    rows = result.all()

    grand_total = sum(float(r.total) for r in rows) if rows else 1
    return [
        {
            "category": r.name,
            "total": float(r.total),
            "percentage": round(float(r.total) / grand_total * 100, 2),
            "transaction_count": r.count,
        }
        for r in rows
    ]


async def get_top_income_sources(
    db: AsyncSession,
    company_id: uuid.UUID,
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = 10,
) -> list[dict]:
    query = (
        select(
            FinancialCategory.name,
            func.sum(FinancialTransaction.amount).label("total"),
            func.count().label("count"),
        )
        .join(FinancialCategory, FinancialTransaction.category_id == FinancialCategory.id)
        .where(
            FinancialTransaction.company_id == company_id,
            FinancialTransaction.type == TransactionType.INCOME,
        )
        .group_by(FinancialCategory.name)
        .order_by(func.sum(FinancialTransaction.amount).desc())
        .limit(limit)
    )
    if date_from:
        query = query.where(FinancialTransaction.date >= date_from)
    if date_to:
        query = query.where(FinancialTransaction.date <= date_to)

    result = await db.execute(query)
    rows = result.all()

    grand_total = sum(float(r.total) for r in rows) if rows else 1
    return [
        {
            "category": r.name,
            "total": float(r.total),
            "percentage": round(float(r.total) / grand_total * 100, 2),
            "transaction_count": r.count,
        }
        for r in rows
    ]

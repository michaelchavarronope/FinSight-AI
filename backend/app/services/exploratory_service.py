import uuid
from datetime import date
from decimal import Decimal

import numpy as np
from sqlalchemy import extract, func, select, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.financial_category import FinancialCategory
from app.models.financial_transaction import FinancialTransaction, TransactionType


async def get_descriptive_stats(
    db: AsyncSession,
    company_id: uuid.UUID,
    tx_type: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> dict:
    query = select(FinancialTransaction.amount).where(
        FinancialTransaction.company_id == company_id
    )
    if tx_type:
        query = query.where(FinancialTransaction.type == tx_type)
    if date_from:
        query = query.where(FinancialTransaction.date >= date_from)
    if date_to:
        query = query.where(FinancialTransaction.date <= date_to)

    result = await db.execute(query)
    amounts = [float(r[0]) for r in result.all()]

    if not amounts:
        return {"count": 0, "message": "No hay datos para el periodo seleccionado"}

    arr = np.array(amounts)
    return {
        "count": len(arr),
        "mean": round(float(np.mean(arr)), 2),
        "median": round(float(np.median(arr)), 2),
        "std_dev": round(float(np.std(arr, ddof=1)), 2) if len(arr) > 1 else 0,
        "min": round(float(np.min(arr)), 2),
        "max": round(float(np.max(arr)), 2),
        "q25": round(float(np.percentile(arr, 25)), 2),
        "q75": round(float(np.percentile(arr, 75)), 2),
        "iqr": round(float(np.percentile(arr, 75) - np.percentile(arr, 25)), 2),
        "total": round(float(np.sum(arr)), 2),
    }


async def get_seasonality_analysis(
    db: AsyncSession,
    company_id: uuid.UUID,
    date_from: date | None = None,
    date_to: date | None = None,
) -> dict:
    query = (
        select(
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
        .group_by("month")
        .order_by("month")
    )
    if date_from:
        query = query.where(FinancialTransaction.date >= date_from)
    if date_to:
        query = query.where(FinancialTransaction.date <= date_to)

    result = await db.execute(query)
    rows = result.all()

    month_names = [
        "", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
        "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
    ]

    incomes = [float(r.income) for r in rows]
    expenses = [float(r.expense) for r in rows]
    avg_income = np.mean(incomes) if incomes else 1

    months = []
    for r in rows:
        income_val = float(r.income)
        months.append({
            "month": int(r.month),
            "month_name": month_names[int(r.month)],
            "income": income_val,
            "expense": float(r.expense),
            "net": round(income_val - float(r.expense), 2),
            "seasonality_index": round(income_val / avg_income, 3) if avg_income > 0 else 0,
        })

    best_month = max(months, key=lambda m: m["income"]) if months else None
    worst_month = min(months, key=lambda m: m["income"]) if months else None

    return {
        "monthly_data": months,
        "best_month": best_month["month_name"] if best_month else None,
        "worst_month": worst_month["month_name"] if worst_month else None,
        "income_std_dev": round(float(np.std(incomes, ddof=1)), 2) if len(incomes) > 1 else 0,
        "income_cv": round(float(np.std(incomes, ddof=1) / np.mean(incomes) * 100), 2) if avg_income > 0 and len(incomes) > 1 else 0,
    }


async def get_trend_analysis(
    db: AsyncSession,
    company_id: uuid.UUID,
    tx_type: str = "income",
    date_from: date | None = None,
    date_to: date | None = None,
) -> dict:
    query = (
        select(
            extract("year", FinancialTransaction.date).label("year"),
            extract("month", FinancialTransaction.date).label("month"),
            func.sum(FinancialTransaction.amount).label("total"),
        )
        .where(
            FinancialTransaction.company_id == company_id,
            FinancialTransaction.type == tx_type,
        )
        .group_by("year", "month")
        .order_by("year", "month")
    )
    if date_from:
        query = query.where(FinancialTransaction.date >= date_from)
    if date_to:
        query = query.where(FinancialTransaction.date <= date_to)

    result = await db.execute(query)
    rows = result.all()

    if len(rows) < 3:
        return {"trend": "insufficient_data", "message": "Se necesitan al menos 3 meses de datos para analizar tendencias"}

    values = np.array([float(r.total) for r in rows])
    x = np.arange(len(values))
    coeffs = np.polyfit(x, values, 1)
    slope = coeffs[0]

    if abs(slope) < np.mean(values) * 0.01:
        direction = "stable"
    elif slope > 0:
        direction = "upward"
    else:
        direction = "downward"

    monthly_growth_pct = (slope / np.mean(values)) * 100 if np.mean(values) != 0 else 0

    # Moving average (3 months)
    moving_avg = []
    for i in range(len(values)):
        if i < 2:
            moving_avg.append(None)
        else:
            moving_avg.append(round(float(np.mean(values[i-2:i+1])), 2))

    data_points = []
    for i, r in enumerate(rows):
        data_points.append({
            "period": f"{int(r.year)}-{int(r.month):02d}",
            "value": float(r.total),
            "trend_line": round(float(coeffs[0] * i + coeffs[1]), 2),
            "moving_avg_3m": moving_avg[i],
        })

    return {
        "type": tx_type,
        "trend": direction,
        "slope": round(float(slope), 2),
        "monthly_growth_pct": round(float(monthly_growth_pct), 2),
        "r_squared": round(float(1 - np.sum((values - np.polyval(coeffs, x))**2) / np.sum((values - np.mean(values))**2)), 4),
        "data_points": data_points,
    }


async def get_income_expense_correlation(
    db: AsyncSession,
    company_id: uuid.UUID,
    date_from: date | None = None,
    date_to: date | None = None,
) -> dict:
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

    if len(rows) < 3:
        return {"correlation": None, "message": "Se necesitan al menos 3 meses de datos"}

    incomes = np.array([float(r.income) for r in rows])
    expenses = np.array([float(r.expense) for r in rows])

    correlation = float(np.corrcoef(incomes, expenses)[0, 1])

    if abs(correlation) < 0.3:
        interpretation = "Correlacion debil"
    elif abs(correlation) < 0.7:
        interpretation = "Correlacion moderada"
    else:
        interpretation = "Correlacion fuerte"

    if correlation > 0:
        interpretation += " positiva: ingresos y gastos tienden a moverse en la misma direccion"
    elif correlation < 0:
        interpretation += " negativa: cuando los ingresos suben, los gastos tienden a bajar"

    data_points = [
        {
            "period": f"{int(r.year)}-{int(r.month):02d}",
            "income": float(r.income),
            "expense": float(r.expense),
        }
        for r in rows
    ]

    return {
        "correlation": round(correlation, 4),
        "interpretation": interpretation,
        "data_points": data_points,
    }


async def get_category_monthly_breakdown(
    db: AsyncSession,
    company_id: uuid.UUID,
    tx_type: str = "expense",
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[dict]:
    query = (
        select(
            extract("year", FinancialTransaction.date).label("year"),
            extract("month", FinancialTransaction.date).label("month"),
            FinancialCategory.name.label("category"),
            func.sum(FinancialTransaction.amount).label("total"),
        )
        .join(FinancialCategory, FinancialTransaction.category_id == FinancialCategory.id)
        .where(
            FinancialTransaction.company_id == company_id,
            FinancialTransaction.type == tx_type,
        )
        .group_by("year", "month", FinancialCategory.name)
        .order_by("year", "month", FinancialCategory.name)
    )
    if date_from:
        query = query.where(FinancialTransaction.date >= date_from)
    if date_to:
        query = query.where(FinancialTransaction.date <= date_to)

    result = await db.execute(query)
    return [
        {
            "period": f"{int(r.year)}-{int(r.month):02d}",
            "category": r.category,
            "total": float(r.total),
        }
        for r in result.all()
    ]

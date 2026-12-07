import uuid
from decimal import Decimal

import numpy as np
from sqlalchemy import extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.financial_transaction import FinancialTransaction, TransactionType


async def get_liquidity_report(db: AsyncSession, company_id: uuid.UUID) -> dict:
    result = await db.execute(
        select(
            extract("year", FinancialTransaction.date).label("year"),
            extract("month", FinancialTransaction.date).label("month"),
            FinancialTransaction.type,
            func.sum(FinancialTransaction.amount).label("total"),
        )
        .where(FinancialTransaction.company_id == company_id)
        .group_by("year", "month", FinancialTransaction.type)
        .order_by("year", "month")
    )
    rows = result.all()

    monthly: dict[str, dict] = {}
    for r in rows:
        period = f"{int(r.year)}-{int(r.month):02d}"
        if period not in monthly:
            monthly[period] = {"income": Decimal("0"), "expenses": Decimal("0")}
        if r.type == TransactionType.INCOME:
            monthly[period]["income"] = Decimal(str(r.total))
        else:
            monthly[period]["expenses"] = Decimal(str(r.total))

    cashflow_history = []
    cumulative = Decimal("0")
    for period in sorted(monthly.keys()):
        m = monthly[period]
        net = m["income"] - m["expenses"]
        cumulative += net
        cashflow_history.append({
            "period": period,
            "income": m["income"],
            "expenses": m["expenses"],
            "net": net,
            "cumulative": cumulative,
        })

    n = len(cashflow_history)
    if n == 0:
        return {
            "current_cash": Decimal("0"),
            "avg_monthly_income": Decimal("0"),
            "avg_monthly_expense": Decimal("0"),
            "avg_monthly_net": Decimal("0"),
            "months_runway": None,
            "cashflow_history": [],
        }

    avg_income = sum(m["income"] for m in cashflow_history) / n
    avg_expense = sum(m["expenses"] for m in cashflow_history) / n
    avg_net = avg_income - avg_expense

    months_runway = None
    if avg_net < 0 and cumulative > 0:
        months_runway = round(float(cumulative / abs(avg_net)), 1)

    return {
        "current_cash": cumulative,
        "avg_monthly_income": round(avg_income, 2),
        "avg_monthly_expense": round(avg_expense, 2),
        "avg_monthly_net": round(avg_net, 2),
        "months_runway": months_runway,
        "cashflow_history": cashflow_history,
    }


async def get_risk_indicators(db: AsyncSession, company_id: uuid.UUID) -> dict:
    result = await db.execute(
        select(
            extract("year", FinancialTransaction.date).label("year"),
            extract("month", FinancialTransaction.date).label("month"),
            FinancialTransaction.type,
            func.sum(FinancialTransaction.amount).label("total"),
        )
        .where(FinancialTransaction.company_id == company_id)
        .group_by("year", "month", FinancialTransaction.type)
        .order_by("year", "month")
    )
    rows = result.all()

    monthly_income = []
    monthly_expense = []
    for r in rows:
        if r.type == TransactionType.INCOME:
            monthly_income.append(float(r.total))
        else:
            monthly_expense.append(float(r.total))

    income_vol = float(np.std(monthly_income) / np.mean(monthly_income) * 100) if monthly_income and np.mean(monthly_income) > 0 else 0
    expense_vol = float(np.std(monthly_expense) / np.mean(monthly_expense) * 100) if monthly_expense and np.mean(monthly_expense) > 0 else 0

    from app.models.financial_category import FinancialCategory
    cat_result = await db.execute(
        select(
            FinancialCategory.name,
            func.sum(FinancialTransaction.amount).label("total"),
        )
        .join(FinancialCategory, FinancialTransaction.category_id == FinancialCategory.id)
        .where(
            FinancialTransaction.company_id == company_id,
            FinancialTransaction.type == TransactionType.EXPENSE,
        )
        .group_by(FinancialCategory.name)
        .order_by(func.sum(FinancialTransaction.amount).desc())
    )
    cat_rows = cat_result.all()

    total_expense = sum(float(r.total) for r in cat_rows) if cat_rows else 0
    top_cat = cat_rows[0] if cat_rows else None
    top_name = top_cat.name if top_cat else "N/A"
    top_pct = round(float(top_cat.total) / total_expense * 100, 1) if top_cat and total_expense > 0 else 0

    expense_concentration = top_pct

    deficit_months = 0
    total_months = max(len(monthly_income), len(monthly_expense))
    income_map: dict[int, float] = {}
    expense_map: dict[int, float] = {}
    idx = 0
    for r in rows:
        key = int(r.year) * 100 + int(r.month)
        if r.type == TransactionType.INCOME:
            income_map[key] = float(r.total)
        else:
            expense_map[key] = float(r.total)
    all_keys = set(income_map.keys()) | set(expense_map.keys())
    for k in all_keys:
        inc = income_map.get(k, 0)
        exp = expense_map.get(k, 0)
        if exp > inc:
            deficit_months += 1

    risk_factors = []
    if income_vol > 30:
        risk_factors.append(f"Alta volatilidad de ingresos ({income_vol:.1f}% CV)")
    if expense_concentration > 40:
        risk_factors.append(f"Alta concentracion de gastos en '{top_name}' ({top_pct}%)")
    if deficit_months > total_months * 0.3:
        risk_factors.append(f"{deficit_months} de {total_months} meses con deficit")
    if expense_vol > 25:
        risk_factors.append(f"Volatilidad de gastos elevada ({expense_vol:.1f}% CV)")

    if len(risk_factors) >= 3:
        risk_level = "alto"
    elif len(risk_factors) >= 1:
        risk_level = "medio"
    else:
        risk_level = "bajo"

    return {
        "expense_concentration": round(expense_concentration, 2),
        "income_volatility": round(income_vol, 2),
        "expense_volatility": round(expense_vol, 2),
        "top_expense_category": top_name,
        "top_expense_pct": top_pct,
        "deficit_months": deficit_months,
        "total_months": total_months,
        "risk_level": risk_level,
        "risk_factors": risk_factors,
    }

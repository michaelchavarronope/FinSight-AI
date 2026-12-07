import sys
import uuid
from datetime import date
from decimal import Decimal
from pathlib import Path

from sqlalchemy import extract, func, select, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.detected_anomaly import AnomalySeverity, DetectedAnomaly
from app.models.financial_category import FinancialCategory
from app.models.financial_transaction import FinancialTransaction, TransactionType
from app.models.model_evaluation import ModelEvaluation
from app.models.model_prediction import ModelPrediction, ModelType

ML_ROOT = Path(__file__).resolve().parents[2].parent / "ml"
if str(ML_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(ML_ROOT.parent))

from ml.forecasting.prophet_model import predict_future, train_and_evaluate, retrain_full
from ml.anomaly_detection.isolation_forest import detect_anomalies


async def _get_monthly_series(
    db: AsyncSession, company_id: uuid.UUID, tx_type: str,
) -> list[dict]:
    result = await db.execute(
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
    return [
        {"period": f"{int(r.year)}-{int(r.month):02d}", "value": float(r.total)}
        for r in result.all()
    ]


async def train_forecast_model(
    db: AsyncSession, company_id: uuid.UUID, model_type: str,
) -> dict:
    tx_type = "income" if model_type in ("income_forecast", "cashflow") else "expense"
    monthly_data = await _get_monthly_series(db, company_id, tx_type)

    if model_type == "cashflow":
        expense_data = await _get_monthly_series(db, company_id, "expense")
        expense_map = {d["period"]: d["value"] for d in expense_data}
        monthly_data = [
            {"period": d["period"], "value": d["value"] - expense_map.get(d["period"], 0)}
            for d in monthly_data
        ]

    result = train_and_evaluate(monthly_data, company_id, model_type)

    if result.get("success"):
        metrics = result["metrics"]
        evaluation = ModelEvaluation(
            company_id=company_id,
            model_type=model_type,
            model_version=result["model_version"],
            mae=Decimal(str(metrics["mae"])),
            rmse=Decimal(str(metrics["rmse"])),
            mape=Decimal(str(metrics["mape"])) if metrics["mape"] is not None else None,
            training_start=date.fromisoformat(result["training_period"]["start"]),
            training_end=date.fromisoformat(result["training_period"]["end"]),
            test_start=date.fromisoformat(result["test_period"]["start"]),
            test_end=date.fromisoformat(result["test_period"]["end"]),
            parameters={"interval_width": 0.80},
            model_path=result["model_path"],
        )
        db.add(evaluation)

    return result


async def get_predictions(
    db: AsyncSession, company_id: uuid.UUID, model_type: str, months_ahead: int,
) -> dict:
    result = await db.execute(
        select(ModelEvaluation)
        .where(
            ModelEvaluation.company_id == company_id,
            ModelEvaluation.model_type == model_type,
        )
        .order_by(ModelEvaluation.created_at.desc())
        .limit(1)
    )
    evaluation = result.scalar_one_or_none()

    if not evaluation or not evaluation.model_path:
        return {
            "success": False,
            "error": f"No hay modelo entrenado para '{model_type}'. Entrene el modelo primero.",
        }

    forecast = predict_future(evaluation.model_path, months_ahead)
    if forecast.get("success"):
        forecast["model_type"] = model_type

        mt = ModelType(model_type)
        for pred in forecast["predictions"]:
            prediction = ModelPrediction(
                company_id=company_id,
                model_type=mt,
                prediction_date=date.fromisoformat(pred["period"] + "-01"),
                predicted_value=Decimal(str(pred["predicted"])),
                lower_bound=Decimal(str(pred["lower_bound"])),
                upper_bound=Decimal(str(pred["upper_bound"])),
                model_version=evaluation.model_version,
            )
            db.add(prediction)

    return forecast


async def run_anomaly_detection(
    db: AsyncSession, company_id: uuid.UUID, contamination: float = 0.05,
) -> dict:
    result = await db.execute(
        select(
            FinancialTransaction.id,
            FinancialTransaction.date,
            FinancialTransaction.amount,
            FinancialTransaction.type,
            FinancialCategory.name.label("category"),
        )
        .join(FinancialCategory, FinancialTransaction.category_id == FinancialCategory.id)
        .where(FinancialTransaction.company_id == company_id)
        .order_by(FinancialTransaction.date)
    )
    rows = result.all()

    transactions = [
        {
            "id": str(r.id),
            "date": r.date.isoformat(),
            "amount": float(r.amount),
            "type": r.type.value,
            "category": r.category,
        }
        for r in rows
    ]

    detection = detect_anomalies(transactions, contamination)

    if detection.get("success") and detection.get("anomalies"):
        for a in detection["anomalies"]:
            if a["transaction_id"]:
                severity_map = {"high": AnomalySeverity.HIGH, "medium": AnomalySeverity.MEDIUM, "low": AnomalySeverity.LOW}
                anomaly = DetectedAnomaly(
                    company_id=company_id,
                    transaction_id=uuid.UUID(a["transaction_id"]),
                    anomaly_score=Decimal(str(a["anomaly_score"])),
                    severity=severity_map[a["severity"]],
                    explanation=a["explanation"],
                )
                db.add(anomaly)

    return detection

import uuid
from datetime import date, datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from prophet import Prophet

from ml.evaluation.metrics import evaluate_forecast

MODELS_DIR = Path(__file__).resolve().parent.parent / "saved_models"
MODELS_DIR.mkdir(exist_ok=True)

MIN_MONTHS = 6


def prepare_data(monthly_data: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(monthly_data)
    df["ds"] = pd.to_datetime(df["period"] + "-01")
    df = df.rename(columns={"value": "y"})
    df = df[["ds", "y"]].sort_values("ds").reset_index(drop=True)
    return df


def train_and_evaluate(
    monthly_data: list[dict],
    company_id: uuid.UUID,
    model_type: str,
    test_months: int = 3,
) -> dict:
    if len(monthly_data) < MIN_MONTHS:
        return {
            "success": False,
            "error": f"Se necesitan al menos {MIN_MONTHS} meses de datos historicos. "
                     f"Actualmente hay {len(monthly_data)} meses.",
            "required_months": MIN_MONTHS,
            "current_months": len(monthly_data),
        }

    df = prepare_data(monthly_data)

    if len(df) <= test_months:
        test_months = max(1, len(df) // 4)

    train_df = df.iloc[:-test_months]
    test_df = df.iloc[-test_months:]

    model = Prophet(
        yearly_seasonality=True if len(df) >= 12 else False,
        weekly_seasonality=False,
        daily_seasonality=False,
        interval_width=0.80,
    )
    model.fit(train_df)

    test_forecast = model.predict(test_df[["ds"]])
    actual = test_df["y"].values
    predicted = test_forecast["yhat"].values
    metrics = evaluate_forecast(actual, predicted)

    version = datetime.now().strftime("%Y%m%d_%H%M%S")
    model_filename = f"{model_type}_{company_id}_{version}.joblib"
    model_path = MODELS_DIR / model_filename
    joblib.dump(model, model_path)

    actual_vs_predicted = []
    for i, (_, row) in enumerate(test_df.iterrows()):
        actual_vs_predicted.append({
            "period": row["ds"].strftime("%Y-%m"),
            "actual": round(float(actual[i]), 2),
            "predicted": round(float(predicted[i]), 2),
            "lower": round(float(test_forecast.iloc[i]["yhat_lower"]), 2),
            "upper": round(float(test_forecast.iloc[i]["yhat_upper"]), 2),
        })

    return {
        "success": True,
        "model_type": model_type,
        "model_version": version,
        "model_path": str(model_path),
        "metrics": metrics,
        "training_period": {
            "start": train_df["ds"].min().strftime("%Y-%m-%d"),
            "end": train_df["ds"].max().strftime("%Y-%m-%d"),
            "months": len(train_df),
        },
        "test_period": {
            "start": test_df["ds"].min().strftime("%Y-%m-%d"),
            "end": test_df["ds"].max().strftime("%Y-%m-%d"),
            "months": len(test_df),
        },
        "actual_vs_predicted": actual_vs_predicted,
    }


def predict_future(
    model_path: str,
    months_ahead: int = 6,
) -> dict:
    model_file = Path(model_path)
    if not model_file.exists():
        return {"success": False, "error": "Modelo no encontrado. Entrene el modelo primero."}

    model: Prophet = joblib.load(model_file)

    last_date = model.history["ds"].max()
    future_dates = pd.date_range(
        start=last_date + pd.DateOffset(months=1),
        periods=months_ahead,
        freq="MS",
    )
    future_df = pd.DataFrame({"ds": future_dates})
    forecast = model.predict(future_df)

    predictions = []
    for _, row in forecast.iterrows():
        predictions.append({
            "period": row["ds"].strftime("%Y-%m"),
            "predicted": round(float(row["yhat"]), 2),
            "lower_bound": round(float(row["yhat_lower"]), 2),
            "upper_bound": round(float(row["yhat_upper"]), 2),
        })

    return {
        "success": True,
        "months_ahead": months_ahead,
        "predictions": predictions,
    }


def retrain_full(
    monthly_data: list[dict],
    company_id: uuid.UUID,
    model_type: str,
) -> dict:
    if len(monthly_data) < MIN_MONTHS:
        return {
            "success": False,
            "error": f"Se necesitan al menos {MIN_MONTHS} meses. Hay {len(monthly_data)}.",
        }

    df = prepare_data(monthly_data)

    model = Prophet(
        yearly_seasonality=True if len(df) >= 12 else False,
        weekly_seasonality=False,
        daily_seasonality=False,
        interval_width=0.80,
    )
    model.fit(df)

    version = datetime.now().strftime("%Y%m%d_%H%M%S")
    model_filename = f"{model_type}_{company_id}_{version}.joblib"
    model_path = MODELS_DIR / model_filename
    joblib.dump(model, model_path)

    return {
        "success": True,
        "model_type": model_type,
        "model_version": version,
        "model_path": str(model_path),
        "training_months": len(df),
    }

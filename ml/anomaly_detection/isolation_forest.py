import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


MIN_TRANSACTIONS = 30


def detect_anomalies(
    transactions: list[dict],
    contamination: float = 0.05,
) -> dict:
    if len(transactions) < MIN_TRANSACTIONS:
        return {
            "success": False,
            "error": f"Se necesitan al menos {MIN_TRANSACTIONS} transacciones. "
                     f"Hay {len(transactions)}.",
        }

    df = pd.DataFrame(transactions)

    df["date_parsed"] = pd.to_datetime(df["date"])
    df["month"] = df["date_parsed"].dt.month
    df["day_of_week"] = df["date_parsed"].dt.dayofweek
    df["day_of_month"] = df["date_parsed"].dt.day

    category_means = df.groupby("category")["amount"].transform("mean")
    df["amount_vs_category_mean"] = df["amount"] / category_means.replace(0, 1)

    monthly_means = df.groupby("month")["amount"].transform("mean")
    df["amount_vs_monthly_mean"] = df["amount"] / monthly_means.replace(0, 1)

    features = ["amount", "month", "day_of_week", "day_of_month",
                 "amount_vs_category_mean", "amount_vs_monthly_mean"]

    X = df[features].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = IsolationForest(
        contamination=contamination,
        random_state=42,
        n_estimators=200,
    )
    df["prediction"] = model.fit_predict(X_scaled)
    df["anomaly_score"] = -model.score_samples(X_scaled)

    anomalies_df = df[df["prediction"] == -1].copy()
    anomalies_df = anomalies_df.sort_values("anomaly_score", ascending=False)

    score_min = df["anomaly_score"].min()
    score_max = df["anomaly_score"].max()
    score_range = score_max - score_min if score_max > score_min else 1

    anomalies = []
    for _, row in anomalies_df.iterrows():
        normalized_score = (row["anomaly_score"] - score_min) / score_range

        if normalized_score > 0.7:
            severity = "high"
        elif normalized_score > 0.4:
            severity = "medium"
        else:
            severity = "low"

        reasons = []
        if row["amount_vs_category_mean"] > 2.5:
            reasons.append(
                f"Monto {row['amount_vs_category_mean']:.1f}x mayor que el promedio de la categoria '{row['category']}'"
            )
        elif row["amount_vs_category_mean"] < 0.3:
            reasons.append(
                f"Monto inusualmente bajo ({row['amount_vs_category_mean']:.1f}x) para la categoria '{row['category']}'"
            )

        if row["amount_vs_monthly_mean"] > 2.5:
            reasons.append(f"Monto {row['amount_vs_monthly_mean']:.1f}x mayor que el promedio del mes")

        if not reasons:
            reasons.append("Combinacion inusual de monto, fecha y categoria respecto al patron historico")

        anomalies.append({
            "transaction_id": row.get("id"),
            "date": str(row["date"]),
            "type": row.get("type", ""),
            "category": row["category"],
            "amount": float(row["amount"]),
            "anomaly_score": round(float(row["anomaly_score"]), 4),
            "normalized_score": round(float(normalized_score), 4),
            "severity": severity,
            "explanation": ". ".join(reasons),
        })

    return {
        "success": True,
        "total_transactions": len(df),
        "anomalies_detected": len(anomalies),
        "contamination_rate": contamination,
        "anomalies": anomalies,
        "severity_counts": {
            "high": sum(1 for a in anomalies if a["severity"] == "high"),
            "medium": sum(1 for a in anomalies if a["severity"] == "medium"),
            "low": sum(1 for a in anomalies if a["severity"] == "low"),
        },
    }

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.detected_anomaly import DetectedAnomaly
from app.models.user import User
from app.schemas.anomalies import AnomalyDetectionResponse
from app.services.ml_service import run_anomaly_detection

router = APIRouter(prefix="/anomalies", tags=["anomalies"])


@router.post("/detect", response_model=AnomalyDetectionResponse)
async def detect(
    contamination: float = Query(0.05, ge=0.01, le=0.20),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await run_anomaly_detection(db, current_user.company_id, contamination)


@router.get("/history")
async def anomaly_history(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(DetectedAnomaly)
        .where(DetectedAnomaly.company_id == current_user.company_id)
        .order_by(DetectedAnomaly.anomaly_score.desc())
        .limit(100)
    )
    anomalies = result.scalars().all()
    return [
        {
            "id": str(a.id),
            "transaction_id": str(a.transaction_id),
            "anomaly_score": float(a.anomaly_score),
            "severity": a.severity.value,
            "explanation": a.explanation,
            "is_reviewed": a.is_reviewed,
            "created_at": a.created_at.isoformat(),
        }
        for a in anomalies
    ]

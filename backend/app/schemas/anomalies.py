from pydantic import BaseModel


class AnomalyItem(BaseModel):
    transaction_id: str | None
    date: str
    type: str
    category: str
    amount: float
    anomaly_score: float
    normalized_score: float
    severity: str
    explanation: str


class SeverityCounts(BaseModel):
    high: int
    medium: int
    low: int


class AnomalyDetectionResponse(BaseModel):
    success: bool
    error: str | None = None
    total_transactions: int | None = None
    anomalies_detected: int | None = None
    contamination_rate: float | None = None
    anomalies: list[AnomalyItem] | None = None
    severity_counts: SeverityCounts | None = None
    required_transactions: int | None = None
    current_transactions: int | None = None

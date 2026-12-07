from pydantic import BaseModel


class ForecastMetrics(BaseModel):
    mae: float
    rmse: float
    mape: float | None
    n_samples: int


class PeriodInfo(BaseModel):
    start: str
    end: str
    months: int


class ActualVsPredicted(BaseModel):
    period: str
    actual: float
    predicted: float
    lower: float
    upper: float


class TrainResponse(BaseModel):
    success: bool
    error: str | None = None
    model_type: str | None = None
    model_version: str | None = None
    metrics: ForecastMetrics | None = None
    training_period: PeriodInfo | None = None
    test_period: PeriodInfo | None = None
    actual_vs_predicted: list[ActualVsPredicted] | None = None
    required_months: int | None = None
    current_months: int | None = None


class PredictionItem(BaseModel):
    period: str
    predicted: float
    lower_bound: float
    upper_bound: float


class PredictResponse(BaseModel):
    success: bool
    error: str | None = None
    months_ahead: int | None = None
    model_type: str | None = None
    predictions: list[PredictionItem] | None = None

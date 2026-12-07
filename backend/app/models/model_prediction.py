import enum
import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Enum, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey


class ModelType(str, enum.Enum):
    INCOME_FORECAST = "income_forecast"
    EXPENSE_FORECAST = "expense_forecast"
    CASHFLOW = "cashflow"


class ModelPrediction(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "model_predictions"

    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    model_type: Mapped[ModelType] = mapped_column(Enum(ModelType), nullable=False)
    prediction_date: Mapped[date] = mapped_column(Date, nullable=False)
    predicted_value: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    lower_bound: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    upper_bound: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    model_version: Mapped[str] = mapped_column(String(50), nullable=False)

    company = relationship("Company", back_populates="predictions")

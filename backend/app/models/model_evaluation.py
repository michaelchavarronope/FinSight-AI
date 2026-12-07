import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey


class ModelEvaluation(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "model_evaluations"

    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    model_type: Mapped[str] = mapped_column(String(50), nullable=False)
    model_version: Mapped[str] = mapped_column(String(50), nullable=False)
    mae: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    rmse: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    mape: Mapped[Decimal | None] = mapped_column(Numeric(8, 4))
    training_start: Mapped[date] = mapped_column(Date, nullable=False)
    training_end: Mapped[date] = mapped_column(Date, nullable=False)
    test_start: Mapped[date] = mapped_column(Date, nullable=False)
    test_end: Mapped[date] = mapped_column(Date, nullable=False)
    parameters: Mapped[dict | None] = mapped_column(JSONB)
    model_path: Mapped[str | None] = mapped_column(String(500))

    company = relationship("Company", back_populates="evaluations")

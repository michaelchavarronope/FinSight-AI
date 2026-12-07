from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey


class Company(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    tax_id: Mapped[str | None] = mapped_column(String(50), unique=True)
    industry: Mapped[str | None] = mapped_column(String(100))
    currency: Mapped[str] = mapped_column(String(10), default="COP")

    users = relationship("User", back_populates="company")
    categories = relationship("FinancialCategory", back_populates="company")
    accounts = relationship("FinancialAccount", back_populates="company")
    transactions = relationship("FinancialTransaction", back_populates="company")
    imports = relationship("DataImport", back_populates="company")
    predictions = relationship("ModelPrediction", back_populates="company")
    evaluations = relationship("ModelEvaluation", back_populates="company")
    anomalies = relationship("DetectedAnomaly", back_populates="company")
    alerts = relationship("FinancialAlert", back_populates="company")

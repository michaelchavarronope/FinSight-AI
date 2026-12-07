import enum
import uuid

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey


class CategoryType(str, enum.Enum):
    INCOME = "income"
    EXPENSE = "expense"


class FinancialCategory(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "financial_categories"

    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    type: Mapped[CategoryType] = mapped_column(Enum(CategoryType), nullable=False)
    parent_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("financial_categories.id"))

    company = relationship("Company", back_populates="categories")
    parent = relationship("FinancialCategory", remote_side="FinancialCategory.id", back_populates="children")
    children = relationship("FinancialCategory", back_populates="parent")
    transactions = relationship("FinancialTransaction", back_populates="category")

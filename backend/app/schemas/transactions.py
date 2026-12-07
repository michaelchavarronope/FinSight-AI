import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel


class TransactionOut(BaseModel):
    id: uuid.UUID
    date: date
    type: str
    category_name: str | None = None
    amount: Decimal
    description: str | None
    reference: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class TransactionListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[TransactionOut]

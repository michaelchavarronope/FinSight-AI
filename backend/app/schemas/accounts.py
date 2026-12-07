import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class AccountCreate(BaseModel):
    name: str
    account_type: str = "bank"
    initial_balance: Decimal = Decimal("0")


class AccountOut(BaseModel):
    id: uuid.UUID
    name: str
    account_type: str
    initial_balance: Decimal
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AccountUpdate(BaseModel):
    name: str | None = None
    account_type: str | None = None
    is_active: bool | None = None

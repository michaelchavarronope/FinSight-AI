import uuid
from datetime import datetime

from pydantic import BaseModel


class AlertOut(BaseModel):
    id: uuid.UUID
    alert_type: str
    severity: str
    message: str
    is_read: bool
    related_entity_type: str | None
    related_entity_id: uuid.UUID | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AlertUpdate(BaseModel):
    is_read: bool

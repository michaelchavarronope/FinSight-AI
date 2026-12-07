import uuid
from datetime import datetime

from pydantic import BaseModel


class ImportErrorDetail(BaseModel):
    row: int
    column: str
    value: str
    reason: str


class ImportResponse(BaseModel):
    import_id: uuid.UUID
    filename: str
    status: str
    total_rows: int
    imported_rows: int
    rejected_rows: int
    duplicates_skipped: int
    errors: list[ImportErrorDetail]
    warnings: list[str]


class ImportListItem(BaseModel):
    id: uuid.UUID
    filename: str
    status: str
    total_rows: int | None
    imported_rows: int | None
    rejected_rows: int | None
    created_at: datetime

    model_config = {"from_attributes": True}

from pydantic import BaseModel


class AssistantQuery(BaseModel):
    message: str


class AssistantResponse(BaseModel):
    answer: str
    intent: str | None = None
    data: dict | None = None

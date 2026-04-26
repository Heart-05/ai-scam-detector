from datetime import datetime
from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    message: str = Field(..., min_length=3, max_length=5000)
    source_type: str = "manual"


class PredictResponse(BaseModel):
    label: str
    confidence: float
    reasons: list[str]
    message_id: int
    prediction_id: int


class HistoryItem(BaseModel):
    message_id: int
    prediction_id: int
    message_text: str
    source_type: str
    predicted_label: str
    confidence_score: float
    explanation: str
    created_at: datetime

    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    total_messages: int
    total_scams: int
    total_not_scams: int
    average_confidence: float
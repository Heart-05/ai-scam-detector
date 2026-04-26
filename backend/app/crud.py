from sqlalchemy.orm import Session
from sqlalchemy import func

from . import models


def create_prediction_record(
    db: Session,
    message_text: str,
    source_type: str,
    label: str,
    confidence: float,
    reasons: list[str],
):
    message = models.Message(
        message_text=message_text,
        source_type=source_type,
    )
    db.add(message)
    db.flush()

    prediction = models.Prediction(
        message_id=message.id,
        predicted_label=label,
        confidence_score=confidence,
        explanation="; ".join(reasons),
    )
    db.add(prediction)
    db.commit()
    db.refresh(message)
    db.refresh(prediction)

    return message, prediction


def get_history(db: Session, limit: int = 20):
    rows = (
        db.query(models.Message, models.Prediction)
        .join(models.Prediction, models.Prediction.message_id == models.Message.id)
        .order_by(models.Message.created_at.desc())
        .limit(limit)
        .all()
    )

    result = []
    for message, prediction in rows:
        result.append(
            {
                "message_id": message.id,
                "prediction_id": prediction.id,
                "message_text": message.message_text,
                "source_type": message.source_type,
                "predicted_label": prediction.predicted_label,
                "confidence_score": prediction.confidence_score,
                "explanation": prediction.explanation,
                "created_at": message.created_at,
            }
        )

    return result


def get_dashboard_stats(db: Session):
    total_messages = db.query(func.count(models.Message.id)).scalar() or 0

    total_scams = (
        db.query(func.count(models.Prediction.id))
        .filter(models.Prediction.predicted_label == "Scam")
        .scalar()
        or 0
    )

    total_not_scams = (
        db.query(func.count(models.Prediction.id))
        .filter(models.Prediction.predicted_label == "Not Scam")
        .scalar()
        or 0
    )

    average_confidence = (
        db.query(func.avg(models.Prediction.confidence_score)).scalar() or 0
    )

    return {
        "total_messages": total_messages,
        "total_scams": total_scams,
        "total_not_scams": total_not_scams,
        "average_confidence": float(average_confidence),
    }
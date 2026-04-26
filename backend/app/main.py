from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import crud, schemas
from .database import Base, engine, get_db
from .ml import load_artifacts, predict_message

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Scam Message Detection System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    load_artifacts()

@app.get("/")
def root():
    return {"message": "AI Scam Message Detection API is running"}

@app.post("/predict", response_model=schemas.PredictResponse)
def predict(payload: schemas.PredictRequest, db: Session = Depends(get_db)):
    try:
        result = predict_message(payload.message)

        message, prediction = crud.create_prediction_record(
            db=db,
            message_text=payload.message,
            source_type=payload.source_type,
            label=result["label"],
            confidence=result["confidence"],
            reasons=result["reasons"],
        )

        return {
            "label": result["label"],
            "confidence": result["confidence"],
            "reasons": result["reasons"],
            "message_id": message.id,
            "prediction_id": prediction.id,
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Model files not found. Please train the model first."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )

@app.get("/history", response_model=list[schemas.HistoryItem])
def history(limit: int = 20, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 100))
    return crud.get_history(db, limit)

@app.get("/dashboard", response_model=schemas.DashboardStats)
def dashboard(db: Session = Depends(get_db)):
    return crud.get_dashboard_stats(db)
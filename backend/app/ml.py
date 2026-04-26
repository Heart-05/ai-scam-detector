import re
from pathlib import Path
import joblib

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "model"
MODEL_PATH = MODEL_DIR / "scam_model.pkl"
VECTORIZER_PATH = MODEL_DIR / "vectorizer.pkl"

model = None
vectorizer = None


def load_artifacts() -> None:
    global model, vectorizer

    if not MODEL_PATH.exists() or not VECTORIZER_PATH.exists():
        raise FileNotFoundError(
            "Model files not found. Run `python train_model.py` inside backend first."
        )

    model = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)


def preprocess_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"http[s]?://\S+|www\.\S+", " url ", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


SUSPICIOUS_KEYWORDS = {
    "urgent": "Contains urgency language",
    "verify": "Requests account verification",
    "click": "Contains click instruction",
    "winner": "Claims you won something",
    "claim": "Prompts reward claim",
    "account": "Mentions account action",
    "bank": "Mentions financial institution",
    "otp": "Mentions OTP or security code",
    "password": "Mentions password",
    "free": "Offers something for free",
    "prize": "Mentions prize or reward",
    "suspended": "Uses threat or suspension language",
    "immediately": "Pushes immediate action",
}


def extract_reasons(message: str) -> list[str]:
    reasons = []
    lower_msg = message.lower()

    for word, reason in SUSPICIOUS_KEYWORDS.items():
        if word in lower_msg:
            reasons.append(reason)

    if re.search(r"http[s]?://|www\.", lower_msg):
        reasons.append("Contains a URL")

    if re.search(r"\b\d{4,}\b", message):
        reasons.append("Contains long numeric pattern")

    if re.search(r"\b(act now|limited time|final notice|avoid closure)\b", lower_msg):
        reasons.append("Uses pressure-based phrasing")

    return reasons


def predict_message(message: str) -> dict:
    global model, vectorizer

    if model is None or vectorizer is None:
        load_artifacts()

    cleaned_message = preprocess_text(message)
    transformed_message = vectorizer.transform([cleaned_message])

    prediction = model.predict(transformed_message)[0]

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(transformed_message)[0]
        confidence = float(max(probabilities))
    else:
        confidence = 0.0

    label = "Scam" if int(prediction) == 1 else "Not Scam"

    reasons = extract_reasons(message)

    if not reasons:
        if label == "Scam":
            reasons = ["Model detected suspicious text patterns"]
        else:
            reasons = ["No strong scam indicators detected"]

    return {
        "label": label,
        "confidence": round(confidence, 4),
        "reasons": reasons,
    }
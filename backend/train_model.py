from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

print("Starting model training...")

data = [
    ("You have won money click here now", 1),
    ("Verify your bank account immediately", 1),
    ("Claim your free prize today", 1),
    ("Your parcel is on hold pay now", 1),
    ("Meeting has been moved to 3 PM", 0),
    ("Please send me the notes", 0),
    ("Lunch is ready at home", 0),
    ("Your OTP is 1234 do not share it", 0),
    ("Let us meet tomorrow morning", 0),
    ("Project review is on Friday", 0),
]

df = pd.DataFrame(data, columns=["message", "label"])

X_train, X_test, y_train, y_test = train_test_split(
    df["message"], df["label"], test_size=0.2, random_state=42
)

vectorizer = TfidfVectorizer()
X_train_vec = vectorizer.fit_transform(X_train)

model = LogisticRegression()
model.fit(X_train_vec, y_train)

model_dir = Path(__file__).resolve().parent / "model"
model_dir.mkdir(exist_ok=True)

model_path = model_dir / "scam_model.pkl"
vectorizer_path = model_dir / "vectorizer.pkl"

joblib.dump(model, model_path)
joblib.dump(vectorizer, vectorizer_path)

print("Model trained and saved successfully.")
print(f"Saved model to: {model_path}")
print(f"Saved vectorizer to: {vectorizer_path}")
print("Model exists:", model_path.exists())
print("Vectorizer exists:", vectorizer_path.exists())
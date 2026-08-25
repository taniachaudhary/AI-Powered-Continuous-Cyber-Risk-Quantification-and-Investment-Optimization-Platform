from pathlib import Path
import json
import joblib
import pandas as pd

from train_ai_model import train_and_save

BASE = Path(__file__).resolve().parent
MODEL_PATH = BASE / "ai_incident_model.joblib"
METRICS_PATH = BASE / "ai_model_metrics.json"

FEATURES = [
    "cvss",
    "criticality",
    "internet_exposed",
    "mfa",
    "edr",
    "patched",
]

def yes_no_to_int(value):
    return 1 if str(value).strip().lower() == "yes" else 0

def ensure_model():
    if not MODEL_PATH.exists() or not METRICS_PATH.exists():
        train_and_save()

def load_model():
    ensure_model()
    return joblib.load(MODEL_PATH)

def load_metrics():
    ensure_model()
    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))

def asset_to_features(asset_row):
    return pd.DataFrame([{
        "cvss": float(asset_row["cvss"]),
        "criticality": int(asset_row["criticality"]),
        "internet_exposed": yes_no_to_int(asset_row["internet_exposed"]),
        "mfa": yes_no_to_int(asset_row["mfa"]),
        "edr": yes_no_to_int(asset_row["edr"]),
        "patched": yes_no_to_int(asset_row["patched"]),
    }])

def predict_incident_probability(asset_row):
    model = load_model()
    X = asset_to_features(asset_row)
    return float(model.predict_proba(X)[0, 1])

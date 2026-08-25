from pathlib import Path
import json
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

BASE = Path(__file__).resolve().parent
DATA_PATH = BASE / "synthetic_incidents.csv"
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

def train_and_save():
    # Each row represents a hypothetical annual asset snapshot.\n    # incident_occurred = 1 means a material incident occurred in the following year.\n    df = pd.read_csv(DATA_PATH)

    X = df[FEATURES]
    y = df["incident_occurred"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y,
    )

    model = Pipeline([
        ("scale", StandardScaler()),
        ("model", LogisticRegression(max_iter=1000, random_state=42)),
    ])

    model.fit(X_train, y_train)

    pred = model.predict(X_test)
    prob = model.predict_proba(X_test)[:, 1]

    metrics = {
        "accuracy": float(accuracy_score(y_test, pred)),
        "precision": float(precision_score(y_test, pred, zero_division=0)),
        "recall": float(recall_score(y_test, pred, zero_division=0)),
        "f1": float(f1_score(y_test, pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, prob)),
        "training_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
    }

    joblib.dump(model, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    return metrics

if __name__ == "__main__":
    m = train_and_save()
    print("AI model trained.")
    for k, v in m.items():
        print(f"{k}: {v}")

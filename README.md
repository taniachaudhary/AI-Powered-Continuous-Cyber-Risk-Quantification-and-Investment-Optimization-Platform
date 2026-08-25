# CyberQuant AI - SIH Round 1 with Basic ML

This version includes a basic machine-learning model.

## What the AI model does

A Logistic Regression classifier predicts the probability of a cyber incident
from these features:

- CVSS
- Asset criticality
- Internet exposure
- MFA status
- EDR status
- Patch status

The model is trained on `synthetic_incidents.csv`.

The output probability is used in:

Expected Annual Loss = AI probability × Financial Impact

## Run

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
pip install -r requirements.txt
python train_ai_model.py
streamlit run app.py
```

macOS/Linux:

```bash
source venv/bin/activate
pip install -r requirements.txt
python train_ai_model.py
streamlit run app.py
```

## Important limitation

The training dataset is synthetic and is used only to demonstrate the ML
pipeline for SIH Round 1. It must not be described as a production-quality
breach prediction model.

For Round 2, the likelihood layer can be improved with real NVD/CVSS, EPSS,
CISA KEV, and organisation-specific telemetry.

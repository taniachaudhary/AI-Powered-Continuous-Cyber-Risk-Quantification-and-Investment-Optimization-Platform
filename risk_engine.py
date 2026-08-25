import pandas as pd
from ai_model import predict_incident_probability

def yes(value):
    return str(value).strip().lower() == "yes"

def calculate_asset_risk(row):
    likelihood = predict_incident_probability(row)
    impact = float(row["financial_impact"])
    eal = likelihood * impact

    return {
        "asset_id": row["asset_id"],
        "asset_name": row["asset_name"],
        "department": row["department"],
        "criticality": int(row["criticality"]),
        "cvss": float(row["cvss"]),
        "likelihood": likelihood,
        "financial_impact": impact,
        "expected_annual_loss": eal,
    }

def calculate_all_risks(assets_df):
    rows = [calculate_asset_risk(row) for _, row in assets_df.iterrows()]
    return pd.DataFrame(rows)

def explain_risk(row):
    reasons = []

    if yes(row["internet_exposed"]):
        reasons.append("The asset is internet-facing.")

    if float(row["cvss"]) >= 9.0:
        reasons.append("The vulnerability severity is critical (CVSS ≥ 9).")
    elif float(row["cvss"]) >= 7.0:
        reasons.append("The vulnerability severity is high (CVSS ≥ 7).")

    if int(row["criticality"]) >= 5:
        reasons.append("The asset is business-critical.")

    if not yes(row["mfa"]):
        reasons.append("MFA is not enabled.")

    if not yes(row["edr"]):
        reasons.append("EDR is not enabled.")

    if not yes(row["patched"]):
        reasons.append("The vulnerability is not patched.")

    return reasons or ["The modelled risk is driven by the available asset and control features."]

def simulate_controls(asset_row, enable_mfa=False, apply_patch=False, enable_edr=False):
    new_row = asset_row.copy()

    if enable_mfa:
        new_row["mfa"] = "Yes"
    if apply_patch:
        new_row["patched"] = "Yes"
    if enable_edr:
        new_row["edr"] = "Yes"

    before = calculate_asset_risk(asset_row)
    after = calculate_asset_risk(new_row)

    return before, after

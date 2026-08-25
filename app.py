import streamlit as st
import pandas as pd

from risk_engine import calculate_all_risks, explain_risk, simulate_controls
from optimizer import optimise_budget
from ai_model import load_metrics, predict_incident_probability

st.set_page_config(
    page_title="CyberQuant AI - Round 1",
    page_icon="🛡️",
    layout="wide",
)

def inr(value):
    value = float(value)
    crore = 10_000_000
    lakh = 100_000

    if value >= crore:
        return f"₹{value/crore:.2f} Cr"
    if value >= lakh:
        return f"₹{value/lakh:.2f} L"
    return f"₹{value:,.0f}"

@st.cache_data
def load_data():
    assets = pd.read_csv("assets.csv")
    mitigations = pd.read_csv("mitigations.csv")
    return assets, mitigations

assets, mitigations = load_data()
risks = calculate_all_risks(assets)

st.title("")
st.caption("AI-Powered Financial Cyber Risk Prototype")

page = st.sidebar.radio(
    "Navigation",
    [
        "Executive Dashboard",
        "AI Risk Predictor",
        "Asset Risk Analysis",
        "What-if Simulator",
        "Budget Optimiser",
    ],
)

if page == "Executive Dashboard":
    total_risk = risks["expected_annual_loss"].sum()
    highest = risks.sort_values("expected_annual_loss", ascending=False).iloc[0]
    critical_count = int((assets["cvss"] >= 9.0).sum())
    unpatched_count = int((assets["patched"].str.lower() != "yes").sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Expected Annual Loss", inr(total_risk))
    c2.metric("Highest-Risk Asset", highest["asset_name"])
    c3.metric("Critical Vulnerabilities", critical_count)
    c4.metric("Unpatched Assets", unpatched_count)

    st.subheader("Financial Risk by Asset")
    chart_df = risks[["asset_name", "expected_annual_loss"]].set_index("asset_name")
    st.bar_chart(chart_df)

    st.subheader("Top Risk Contributors")
    display = risks.sort_values("expected_annual_loss", ascending=False)[[
        "asset_name","department","cvss","likelihood","financial_impact","expected_annual_loss"
    ]].copy()

    display["likelihood"] = display["likelihood"].map(lambda x: f"{x*100:.1f}%")
    display["financial_impact"] = display["financial_impact"].map(inr)
    display["expected_annual_loss"] = display["expected_annual_loss"].map(inr)
    display.columns = [
        "Asset","Department","CVSS","AI Incident Probability",
        "Potential Impact","Expected Annual Loss"
    ]
    st.dataframe(display, use_container_width=True, hide_index=True)

    st.info(
        "The AI model estimates incident probability. The financial engine then "
        "converts that probability into Expected Annual Loss (₹)."
    )

elif page == "AI Risk Predictor":
    st.header("🤖 Basic AI Incident Probability Model")

    st.write(
        "This Round-1 ML model is a Logistic Regression classifier trained on a "
        "synthetic historical cyber-incident dataset."
    )

    metrics = load_metrics()
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Accuracy", f"{metrics['accuracy']*100:.1f}%")
    m2.metric("Precision", f"{metrics['precision']*100:.1f}%")
    m3.metric("Recall", f"{metrics['recall']*100:.1f}%")
    m4.metric("F1 Score", f"{metrics['f1']*100:.1f}%")
    m5.metric("ROC-AUC", f"{metrics['roc_auc']:.2f}")

    st.subheader("Model Inputs")
    st.write(
        "CVSS, asset criticality, internet exposure, MFA, EDR, and patch status."
    )

    selected = st.selectbox("Select an asset", assets["asset_name"].tolist())
    asset = assets[assets["asset_name"] == selected].iloc[0]

    p = predict_incident_probability(asset)

    st.metric(
        "Predicted Incident Probability",
        f"{p*100:.1f}%"
    )

    if p >= 0.70:
        st.error("Model output: Very High likelihood")
    elif p >= 0.50:
        st.warning("Model output: High likelihood")
    elif p >= 0.30:
        st.info("Model output: Moderate likelihood")
    else:
        st.success("Model output: Lower likelihood")

    st.subheader("Input Features Used")
    feature_table = pd.DataFrame({
        "Feature": ["CVSS","Criticality","Internet Exposed","MFA","EDR","Patched"],
        "Value": [
            asset["cvss"], asset["criticality"], asset["internet_exposed"],
            asset["mfa"], asset["edr"], asset["patched"]
        ]
    })
    st.dataframe(feature_table, use_container_width=True, hide_index=True)

    st.caption(
        "Important: This is a demonstration model trained on synthetic data. "
        "It proves the ML pipeline; it is not a production breach predictor."
    )

elif page == "Asset Risk Analysis":
    st.header("Asset Risk Analysis")

    asset_name = st.selectbox("Choose an asset", assets["asset_name"].tolist())
    asset = assets[assets["asset_name"] == asset_name].iloc[0]
    risk = risks[risks["asset_name"] == asset_name].iloc[0]

    c1, c2, c3 = st.columns(3)
    c1.metric("CVSS", f"{asset['cvss']:.1f}")
    c2.metric("AI Incident Probability", f"{risk['likelihood']*100:.1f}%")
    c3.metric("Expected Annual Loss", inr(risk["expected_annual_loss"]))

    st.subheader("Why is this asset risky?")
    for reason in explain_risk(asset):
        st.write("•", reason)

    st.subheader("Financial Calculation")
    st.code(
        f"""
AI Predicted Probability = {risk['likelihood']:.4f}

Potential Financial Impact = ₹{asset['financial_impact']:,.0f}

Expected Annual Loss
= AI Probability × Financial Impact
= {risk['likelihood']:.4f} × ₹{asset['financial_impact']:,.0f}
= ₹{risk['expected_annual_loss']:,.0f}
"""
    )

elif page == "What-if Simulator":
    st.header("What-if Security Simulator")

    asset_name = st.selectbox("Choose an asset", assets["asset_name"].tolist(), key="sim")
    asset = assets[assets["asset_name"] == asset_name].iloc[0]

    c1, c2, c3 = st.columns(3)
    enable_mfa = c1.checkbox("Enable MFA")
    apply_patch = c2.checkbox("Patch vulnerability")
    enable_edr = c3.checkbox("Enable EDR")

    before, after = simulate_controls(
        asset,
        enable_mfa=enable_mfa,
        apply_patch=apply_patch,
        enable_edr=enable_edr,
    )

    reduction = before["expected_annual_loss"] - after["expected_annual_loss"]

    m1, m2, m3 = st.columns(3)
    m1.metric("Current AI Probability", f"{before['likelihood']*100:.1f}%")
    m2.metric("Simulated AI Probability", f"{after['likelihood']*100:.1f}%")
    m3.metric("Financial Risk Reduction", inr(reduction))

    st.write(
        f"Current EAL: **{inr(before['expected_annual_loss'])}** → "
        f"Simulated EAL: **{inr(after['expected_annual_loss'])}**"
    )

elif page == "Budget Optimiser":
    st.header("Security Investment Optimiser")

    total_risk = risks["expected_annual_loss"].sum()

    budget_lakh = st.number_input(
        "Security budget (₹ lakh)",
        min_value=1.0,
        max_value=100.0,
        value=10.0,
        step=1.0,
    )
    budget = budget_lakh * 100_000

    result = optimise_budget(total_risk, mitigations, budget)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Current Enterprise Risk", inr(total_risk))
    c2.metric("Recommended Spend", inr(result["total_cost"]))
    c3.metric("Estimated Risk Reduction", inr(result["total_reduction"]))
    c4.metric("Remaining Risk", inr(result["remaining_risk"]))

    if result["actions"]:
        rows = [{
            "Action": a["action"],
            "Cost": inr(a["cost"]),
            "Standalone Estimated Reduction": inr(a["estimated_reduction"]),
        } for a in result["actions"]]

        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        st.metric("Estimated ROSI", f"{result['rosi']:.1f}%")
    else:
        st.warning("No mitigation fits inside this budget.")


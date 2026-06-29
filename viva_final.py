import streamlit as st
import pandas as pd

st.set_page_config(page_title="Biomedical Fleet Engine", layout="wide")
st.title("🏥 Biomedical Fleet Risk Management Engine")
st.subheader("Real-Time Central Clinical Alarm & Fleet Registry Matrix")

matrix_data = [
    {"Asset ID": "XR-9000", "Classification": "XRayMachine", "Current Wear Ratio": "15/120 Hrs", "Risk Profile": "12.4%", "Operational Status Alert": "NORMAL"},
    {"Asset ID": "DF-420", "Classification": "Defibrillator", "Current Wear Ratio": "8/80 Hrs", "Risk Profile": "41.5%", "Operational Status Alert": "WARNING"},
    {"Asset ID": "VT-770", "Classification": "MechanicalVentilator", "Current Wear Ratio": "82/90 Hrs", "Risk Profile": "92.4%", "Operational Status Alert": "CRITICAL"},
    {"Asset ID": "IP-105", "Classification": "InfusionPump", "Current Wear Ratio": "64/70 Hrs", "Risk Profile": "78.1%", "Operational Status Alert": "CRITICAL"}
]

df = pd.DataFrame(matrix_data)

def style_status(val):
    if val == "CRITICAL": return "background-color: #ffcccc; color: #cc0000; font-weight: bold;"
    elif val == "WARNING": return "background-color: #ffe6cc; color: #cc6600; font-weight: bold;"
    return "background-color: #e2f0d9; color: #385723;"
st.dataframe(df.style.map(style_status, subset=["Operational Status Alert"]), use_container_width=True)
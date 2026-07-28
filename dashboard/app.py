import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
import pandas as pd
import plotly.express as px

from engine.security_analysis import detect_security_issues
from engine.cost_analysis import detect_cost_issues
from utils.risk_scoring import calculate_final_risk
from utils.report_generator import generate_summary
from genai.insight_generator import generate_ai_insight
from rag.rag_engine import build_vector_store
from copilot_engine import start_chat

start_chat(final_results)


# =========================
# CONFIG
# =========================
st.set_page_config(page_title="Cloud Security Copilot", layout="wide")


# =========================
# UI FIX
# =========================
st.markdown("""
<style>
.stApp {
    background-color: #0f172a;
    color: #f1f5f9;
}

/* HEADINGS */
h1 {font-size: 42px !important;}
h2 {font-size: 30px !important;}
h3 {font-size: 22px !important;}

/* CARD */
.card {
    background: #1e293b;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #334155;
    margin-bottom: 20px;
}

/* FILE UPLOADER */
section[data-testid="stFileUploader"] {
    background: #1e293b;
    padding: 25px;
    border-radius: 12px;
    border: 2px dashed #475569;
}

/* FORCE TEXT VISIBLE */
[data-testid="stFileUploader"] * {
    color: #f1f5f9 !important;
    opacity: 1 !important;
}

/* SUMMARY */
.summary-box {
    background: #020617;
    padding: 20px;
    border-radius: 10px;
    border: 1px solid #334155;
    max-height: 300px;
    overflow-y: auto;
}

/* INPUT */
input {
    background-color: #1e293b !important;
    color: #f1f5f9 !important;
    border-radius: 8px !important;
    border: 1px solid #334155 !important;
}
</style>
""", unsafe_allow_html=True)


# =========================
# HEADER
# =========================
st.title("☁️ GenAI Cloud Security Copilot")
st.markdown("### AI-powered Cloud Risk & Cost Optimization")
st.markdown("---")


# =========================
# FILE UPLOAD
# =========================
st.subheader("📂 Upload Dataset")
uploaded_file = st.file_uploader("Upload your cloud dataset (.csv)", type=["csv"])


# =========================
# MAIN LOGIC
# =========================
if uploaded_file:

    df = pd.read_csv(uploaded_file)

    # BACKEND
    security_results = detect_security_issues(df)
    cost_results, total_waste = detect_cost_issues(df)
    final_results = calculate_final_risk(security_results, cost_results)

    results_df = pd.DataFrame(final_results)

    build_vector_store(final_results)

    # =========================
    # OVERVIEW
    # =========================
    st.header("📊 Risk Overview")

    col1, col2, col3 = st.columns(3)

    high = len(results_df[results_df['severity']=="High"])
    medium = len(results_df[results_df['severity']=="Medium"])
    low = len(results_df[results_df['severity']=="Low"])

    col1.markdown(f'<div class="card"><h3 style="color:#ef4444;">High Risk</h3><h1>{high}</h1></div>', unsafe_allow_html=True)
    col2.markdown(f'<div class="card"><h3 style="color:#facc15;">Medium Risk</h3><h1>{medium}</h1></div>', unsafe_allow_html=True)
    col3.markdown(f'<div class="card"><h3 style="color:#22c55e;">Low Risk</h3><h1>{low}</h1></div>', unsafe_allow_html=True)

    # =========================
    # RISK DISTRIBUTION
    # =========================
    st.subheader("📈 Risk Distribution")

    risk_counts = results_df['severity'].value_counts().reset_index()
    risk_counts.columns = ['severity', 'count']

    bar = px.bar(
        risk_counts,
        x="severity",
        y="count",
        color="severity",
        color_discrete_map={
            "High": "#ef4444",
            "Medium": "#facc15",
            "Low": "#22c55e"
        }
    )
    bar.update_layout(height=280)
    st.plotly_chart(bar, use_container_width=True)

    # =========================
    # COST GRAPH
    # =========================
    st.subheader("💸 Cost Waste per Resource")

    cost_chart = px.bar(
        results_df,
        x="resource_id",
        y="estimated_savings",
        color="severity"
    )
    cost_chart.update_layout(height=280)
    st.plotly_chart(cost_chart, use_container_width=True)

    # =========================
    # HIGH RISK
    # =========================
    st.header("🚨 High Risk Resources")

    high_risk = results_df[results_df['severity']=="High"]

    if not high_risk.empty:
        st.dataframe(high_risk, use_container_width=True)
    else:
        st.success("No high-risk resources 🎉")

    # =========================
    # AI INSIGHTS
    # =========================
    st.header("🤖 AI Remediation Insights")

    for _, row in high_risk.iterrows():
        st.markdown(f"### 🔹 {row['resource_id']}")
        st.write(generate_ai_insight(row))

    # =========================
    # COST OPTIMIZATION
    # =========================
    st.header("💰 Cost Optimization")

    col1, col2 = st.columns(2)

    col1.markdown(f'<div class="card"><h3>Total Cost Waste (USD)</h3><h1>${total_waste}</h1></div>', unsafe_allow_html=True)
    col2.markdown(f'<div class="card"><h3>Total Cost Waste (INR)</h3><h1>₹{round(total_waste*83,2)}</h1></div>', unsafe_allow_html=True)

    # =========================
    # SUMMARY
    # =========================
    st.header("📄 Executive Summary")

    summary = generate_summary(final_results, total_waste)

    st.markdown(f"""
    <div class="summary-box">
    <pre>{summary}</pre>
    </div>
    """, unsafe_allow_html=True)

    # =========================
    # COPILOT
    # =========================
    st.header("💬 AI Copilot")

    st.markdown('<div class="card">', unsafe_allow_html=True)

    questions = [
        "Which resources are highest risk?",
        "How can I reduce cloud cost?",
        "What are the most critical security issues?"
    ]

    selected_q = st.selectbox("Quick Questions", questions)

    if st.button("Ask"):
        response = ask_copilot(selected_q, final_results)
        st.success(response)

    st.subheader("💬 Ask Your Own Question")

    user_input = st.text_input("Type your question here...")

    if st.button("Send Question"):
        if user_input.strip() != "":
            response = ask_copilot(user_input, final_results)
            st.success(response)
        else:
            st.warning("Please enter a question")

    st.markdown('</div>', unsafe_allow_html=True)


# =========================
# FOOTER
# =========================
st.markdown("<hr>", unsafe_allow_html=True)

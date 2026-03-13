# app.py

import streamlit as st
from config import configure_gemini
from llm_engine import simplify_abstract
from validation import validate_fidelity


configure_gemini()

st.set_page_config(page_title="Academic Simplifier", layout="wide")

st.title("📚 Academic Content Simplifier with Fedility Check")
st.caption("EdTech | Hallucination-Controlled | Safety-Filtered LLM System")

abstract = st.text_area(
    "Paste Research Abstract",
    height=250,
    placeholder="Enter academic abstract..."
)

if st.button("Simplify & Validate"):

    if not abstract.strip():
        st.warning("Please enter an abstract.")
        st.stop()

    with st.spinner("Processing with Guardrails..."):

        llm_output, error = simplify_abstract(abstract)

        if error:
            st.error(f"🚫 Guardrail Triggered: {error}")
            st.stop()

        simplified = llm_output["simplified_abstract"]
        keywords = llm_output["keywords"]

        validation = validate_fidelity(abstract, simplified)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("✅ Simplified Abstract")
            st.write(simplified)

        with col2:
            st.subheader("🔑 Keywords")
            st.write(", ".join(keywords))

        st.markdown("---")

        st.subheader("📊 Fidelity Confidence")

        confidence = validation["confidence"]

        if confidence > 80:
            st.success(f"{confidence}% — Low Hallucination Risk")
        elif confidence > 50:
            st.warning(f"{confidence}% — Moderate Risk")
        else:
            st.error(f"{confidence}% — High Risk")

        st.markdown("---")

        st.subheader("🔍 Validation Report")
        st.write("Numbers Match:", validation["numbers_match"])
        st.write("Citations Present:", validation["citations_present"])
        st.write("Issues Detected:", validation["issues_detected"])
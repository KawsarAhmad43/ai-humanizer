import streamlit as st
import requests
import json
import os

# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000/api/v1/humanize")

st.set_page_config(page_title="AI Humanizer", page_icon="", layout="wide")

st.title("AI Humanizer")
st.markdown("Transform AI-generated text into human-like text.")

# Initialize session state for persistence
if "humanized_text" not in st.session_state:
    st.session_state.humanized_text = ""
if "output_area" not in st.session_state:
    st.session_state.output_area = ""
if "output_payload" not in st.session_state:
    st.session_state.output_payload = None

# Sidebar for controls
with st.sidebar:
    st.header("Settings")
    model_name = st.selectbox("Model", ["Gemma 3 4B", "Other"])
    # Tone dropdown removed per user request

# Main layout
col1, col2 = st.columns(2)

with col1:
    st.subheader("Input Text (AI Generated)")
    input_text = st.text_area(
        "Input", 
        height=400, 
        placeholder="Enter the AI-generated text you want to humanize...",
        label_visibility="collapsed"
    )
    
    if st.button("Humanize Text", type="primary", use_container_width=True):
        if input_text:
            try:
                with st.spinner("Processing... (Normalizing -> Retrieving -> Rewriting)"):
                    # Call API
                    payload = {"text": input_text, "tone": "Natural"} # Default to Natural
                    
                    response = requests.post(API_URL, json=payload, timeout=300)
                    
                    if response.status_code == 200:
                        output = response.json()
                        st.session_state.output_payload = output
                        st.session_state.humanized_text = output.get("humanized_text", "")
                        st.session_state["output_area"] = st.session_state.humanized_text
                        st.success("Humanization Complete!")
                        st.rerun()
                    else:
                        st.error(f"API Error ({response.status_code}): {response.text}")
                        
            except requests.exceptions.Timeout:
                st.error("The request timed out. The model might be taking too long to generate text.")
            except Exception as e:
                st.error(f"Error: {e}")
        else:
            st.warning("Please enter some text first.")

with col2:
    st.subheader("Humanized Output")
    
    # Persistent output area
    st.text_area(
        "Humanized Result", 
        height=400, 
        label_visibility="collapsed",
        key="output_area",
        help="The humanized text will appear here."
    )
    
    if st.session_state.humanized_text:
        # Streamlit 1.32+ has st.button with on_click, but for simplicity 
        # let's use a code block for the built-in copy button as it's more reliable
        with st.expander("Quick Copy Selection"):
            st.code(st.session_state.humanized_text, language="text")
            
        # Visualization of internals
        output = st.session_state.output_payload
        if output:
            with st.expander("See System Internals", expanded=False):
                st.write("### 1. Tone Detection")
                st.info(f"Detected Tone: **{output.get('tone_detected', 'Natural')}**")
                
                st.write("### 2. Style Metrics")
                metrics = output.get("input_metrics", {})
                m_cols = st.columns(3)
                m_cols[0].metric("Input Word Count", metrics.get("word_count", 0))
                m_cols[1].metric("Avg Sent Len", f"{metrics.get('avg_sentence_length', 0):.1f}")
                m_cols[2].metric("Complexity Score", f"{metrics.get('complexity_score', 0):.2f}")
                
                st.write("### 3. Humanization Requirements")
                comparison = output.get("comparison", {})
                input_wc = comparison.get("input_word_count", 0)
                output_wc = comparison.get("output_word_count", 0)
                ratio = comparison.get("length_ratio", 0)
                
                req_cols = st.columns(3)
                req_cols[0].metric("Input Words", input_wc)
                req_cols[1].metric("Output Words", output_wc)
                
                # Highlight if ratio exceeds 50% (1.5x)
                ratio_color = "normal" if ratio <= 1.5 else "inverse"
                req_cols[2].metric("Length Expansion", comparison.get("ratio_percentage", "0%"), delta=f"{(ratio-1):.1%}" if ratio > 1 else "0%", delta_color=ratio_color)
                
                if ratio > 1.5:
                    st.warning("⚠️ Length increase exceeds 50% limit!")
                
                st.write("### 4. Processing Performance")
                st.write(f"Pipeline completed in **{output.get('processing_time', 0):.2f}s**")

st.markdown("---")
st.caption("AI Humanizer Project - Powered by RAG & Gemma 3 4B")

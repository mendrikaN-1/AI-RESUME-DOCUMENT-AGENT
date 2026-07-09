"""
app.py

AI Document Agent - Streamlit application.

Workflow:
1. Upload a PDF
2. Extract text
3. Send text to Gemini for summary, action items, and email generation
4. Send the results to an n8n webhook
"""

import streamlit as st
import pandas as pd
from datetime import datetime

from modules.pdf_reader import extract_text_from_pdf, PDFReadError
from modules.gemini_client import GeminiClient, GeminiClientError
from modules.n8n_sender import send_to_n8n, N8nSenderError

st.set_page_config(page_title="AI Document Agent", page_icon="📄", layout="wide")

# ------------------------------------------------------------------
# Session state initialization
# ------------------------------------------------------------------
if "extracted_text" not in st.session_state:
    st.session_state.extracted_text = ""
if "summary" not in st.session_state:
    st.session_state.summary = ""
if "action_items" not in st.session_state:
    st.session_state.action_items = ""
if "email_draft" not in st.session_state:
    st.session_state.email_draft = ""

st.title("📄 AI Document Agent")
st.caption("Upload a PDF, generate a summary, extract action items, draft an email, and send everything to n8n.")

# ------------------------------------------------------------------
# Step 1: Upload PDF
# ------------------------------------------------------------------
st.header("1. Upload PDF")
uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])

if uploaded_file is not None:
    if st.button("Extract Text"):
        with st.spinner("Extracting text from PDF..."):
            try:
                st.session_state.extracted_text = extract_text_from_pdf(uploaded_file)
                st.success("Text extracted successfully.")
            except PDFReadError as exc:
                st.error(f"PDF extraction error: {exc}")
            except Exception as exc:
                st.error(f"Unexpected error: {exc}")

if st.session_state.extracted_text:
    with st.expander("View extracted text", expanded=False):
        st.text_area("Extracted Text", st.session_state.extracted_text, height=250)

# ------------------------------------------------------------------
# Step 2: Generate AI content
# ------------------------------------------------------------------
st.header("2. Generate AI Content")

if st.session_state.extracted_text:
    if st.button("Generate Summary, Action Items & Email"):
        try:
            client = GeminiClient()
        except GeminiClientError as exc:
            st.error(f"Gemini client error: {exc}")
            client = None

        if client:
            with st.spinner("Generating professional summary..."):
                try:
                    summary_prompt = (
                        "You are a professional business assistant. "
                        "Summarize the following document in a clear, concise, and professional manner. "
                        "Keep it under 200 words.\n\n"
                        f"Document:\n{st.session_state.extracted_text}"
                    )
                    st.session_state.summary = client.generate_content(summary_prompt)
                except GeminiClientError as exc:
                    st.error(f"Summary generation failed: {exc}")

            with st.spinner("Extracting key action items..."):
                try:
                    action_items_prompt = (
                        "Extract the key action items from the following document. "
                        "Return them as a clear bullet-point list. "
                        "If there are no explicit action items, infer the most relevant next steps.\n\n"
                        f"Document:\n{st.session_state.extracted_text}"
                    )
                    st.session_state.action_items = client.generate_content(action_items_prompt)
                except GeminiClientError as exc:
                    st.error(f"Action item extraction failed: {exc}")

            with st.spinner("Drafting professional email..."):
                try:
                    email_prompt = (
                        "Write a professional email summarizing the following document. "
                        "The email should include a subject line, a greeting, a concise summary, "
                        "the key action items, and a professional closing.\n\n"
                        f"Document:\n{st.session_state.extracted_text}"
                    )
                    st.session_state.email_draft = client.generate_content(email_prompt)
                except GeminiClientError as exc:
                    st.error(f"Email generation failed: {exc}")

            st.success("AI content generated successfully.")
else:
    st.info("Please upload and extract a PDF first.")

# ------------------------------------------------------------------
# Step 3: Display results
# ------------------------------------------------------------------
if st.session_state.summary or st.session_state.action_items or st.session_state.email_draft:
    st.header("3. Results")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📝 Summary")
        st.write(st.session_state.summary or "Not generated yet.")

        st.subheader("✅ Action Items")
        st.write(st.session_state.action_items or "Not generated yet.")

    with col2:
        st.subheader("📧 Email Draft")
        st.text_area("Generated Email", st.session_state.email_draft or "Not generated yet.", height=350)

# ------------------------------------------------------------------
# Step 4: Send to n8n
# ------------------------------------------------------------------
st.header("4. Send to n8n")

if st.session_state.summary and st.session_state.action_items and st.session_state.email_draft:
    if st.button("Send to n8n Webhook"):
        payload = {
            "timestamp": datetime.utcnow().isoformat(),
            "source_file": uploaded_file.name if uploaded_file else "unknown",
            "summary": st.session_state.summary,
            "action_items": st.session_state.action_items,
            "email_draft": st.session_state.email_draft,
        }

        with st.spinner("Sending data to n8n..."):
            try:
                result = send_to_n8n(payload)
                st.success(f"Data sent successfully. Status code: {result['status_code']}")

                with st.expander("View sent payload"):
                    st.json(payload)

            except N8nSenderError as exc:
                st.error(f"Failed to send data to n8n: {exc}")
else:
    st.info("Generate the summary, action items, and email before sending to n8n.")

# ------------------------------------------------------------------
# Sidebar
# ------------------------------------------------------------------
with st.sidebar:
    st.header("ℹ️ About")
    st.write(
        "AI Document Agent automates document analysis: "
        "extract text from a PDF, generate a summary and action items using Gemini, "
        "draft a professional email, and push the results to an n8n workflow."
    )
    st.markdown("---")
    st.write("**Pipeline steps:**")
    st.write("1. Upload PDF")
    st.write("2. Extract text")
    st.write("3. Generate AI content (Gemini)")
    st.write("4. Send to n8n webhook")
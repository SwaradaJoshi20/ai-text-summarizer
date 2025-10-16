import os
import json
import streamlit as st
import openai
import pandas as pd
from datetime import datetime

# --- Config ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    st.sidebar.error("Set the OPENAI_API_KEY environment variable before running this app.")
openai.api_key = OPENAI_API_KEY

st.set_page_config(page_title="AI Text Summarizer", layout="wide")

st.title("🧠 AI Text Summarizer — Text-to-Insight Generator")
st.markdown("Paste text or upload a file, then generate a summary, extract key insights, and optionally change tone.")

with st.sidebar:
    st.header("Settings")
    model = st.selectbox("Model", ["gpt-3.5-turbo", "gpt-4"], index=0)
    temperature = st.slider("Temperature", 0.0, 1.0, 0.2, 0.05)
    max_tokens = st.number_input("Max tokens", min_value=200, max_value=4000, value=800, step=50)
    st.markdown("---")
    st.header("Output options")
    include_insights = st.checkbox("Extract Key Insights", value=True)
    include_tone_change = st.checkbox("Include Tone Change", value=True)
    tone_option = st.selectbox("Tone (if enabled)", ["Formal", "Friendly", "Concise", "Technical", "Casual"])
    show_word_count = st.checkbox("Show word & character count", value=True)
    save_history = st.checkbox("Save outputs to CSV", value=True)

# Input area
st.subheader("Input Text")
input_method = st.radio("Input method", ("Paste text", "Upload file (.txt or .pdf)"))
text_input = ""
if input_method == "Paste text":
    text_input = st.text_area("Paste your document or article here", height=300)
else:
    uploaded_file = st.file_uploader("Upload a .txt file (PDF not parsed automatically)", type=["txt"])
    if uploaded_file is not None:
        text_input = uploaded_file.read().decode("utf-8")

# Helper: build prompt
def build_prompt(text, include_insights=True, include_tone=True, tone="Formal"):
    instructions = [
        "You are a helpful assistant that converts long text into actionable outputs.",
        "Produce a JSON object with keys: 'summary', 'insights', 'tone_version' (if tone requested), and 'notes'.",
        "Keep 'summary' concise (3-6 sentences).",
        "For 'insights' provide 5 bullet points with the most important takeaways (if requested).",
        "For 'tone_version' rewrite the summary in the requested tone (if requested).",
        "For 'notes' include any assumptions or clarifications (1-2 short sentences).",
        "Output strictly valid JSON — no additional commentary."
    ]
    task = " ".join(instructions)
    prompt = f"{task}\n\nText:\n'''{text}'''\n\nTone: {tone}\nInclude_insights: {str(include_insights)}\nInclude_tone_version: {str(include_tone)}\n\nReturn the JSON."
    return prompt

# Generate button
if st.button("Generate Insights") and text_input.strip():
    with st.spinner("Calling the OpenAI API..."):
        prompt = build_prompt(text_input, include_insights, include_tone_change, tone_option)
        try:
            response = openai.ChatCompletion.create(
                model=model,
                messages=[{"role":"system", "content":"You are a JSON-outputting assistant."},
                          {"role":"user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            raw = response.choices[0].message.content.strip()
            # Attempt to parse JSON from response (robust handling)
            try:
                # If model returns markdown or code fences, strip them
                if raw.startswith("```"):
                    raw = raw.split("```", 2)[-1].strip()
                parsed = json.loads(raw)
            except Exception:
                # Try to find first { ... } block
                start = raw.find("{")
                end = raw.rfind("}") + 1
                parsed = json.loads(raw[start:end])
            # Display outputs
            st.success("Generated successfully")
            st.subheader("Summary")
            st.write(parsed.get("summary", "—"))
            if include_insights:
                st.subheader("Key Insights")
                insights = parsed.get("insights", [])
                if isinstance(insights, list):
                    for i, it in enumerate(insights, 1):
                        st.write(f"{i}. {it}")
                else:
                    st.write(insights)
            if include_tone_change:
                st.subheader(f"Tone: {tone_option}")
                st.write(parsed.get("tone_version", "—"))
            st.subheader("Notes")
            st.write(parsed.get("notes", "—"))

            if show_word_count:
                words = len(text_input.split())
                chars = len(text_input)
                st.info(f"Input Word Count: {words} — Characters: {chars}")

            if save_history:
                out_dir = os.path.join(os.getcwd(), "ai_summarizer_history")
                os.makedirs(out_dir, exist_ok=True)
                filename = datetime.now().strftime("summary_%Y%m%d_%H%M%S.csv")
                df = pd.DataFrame([{
                    "timestamp": datetime.now().isoformat(),
                    "original_text": text_input[:4000],
                    "summary": parsed.get("summary", ""),
                    "insights": json.dumps(parsed.get("insights", "")),
                    "tone_version": parsed.get("tone_version", ""),
                }])
                filepath = os.path.join(out_dir, filename)
                df.to_csv(filepath, index=False)
                st.success(f"Saved output to {filepath}")

            # Offer download
            if st.button("Download results as JSON"):
                st.download_button("Download JSON", json.dumps(parsed, indent=2), file_name="ai_summary.json", mime="application/json")

        except Exception as e:
            st.error(f"OpenAI API error: {e}")
else:
    st.info("Paste text or upload a .txt file, then click 'Generate Insights'.")

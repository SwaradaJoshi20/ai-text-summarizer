# AI Text Summarizer (ai-text-summarizer)

**Project:** Text-to-Insight Generator using OpenAI (GPT-3.5/GPT-4) with a Streamlit UI.  
**Author:** Swarada Joshi

## Features
- Summarization (concise summary)
- Key insights extraction (bullet points)
- Tone change (Formal, Friendly, Concise, Technical, Casual)
- Word & character count display
- Save outputs to CSV/history
- Download results as JSON

## Setup

1. **Clone or download** this folder.
2. Create a Python virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux / macOS
   venv\Scripts\activate   # Windows
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Set your OpenAI API key** as an environment variable:
   ```bash
   export OPENAI_API_KEY='your_api_key_here'  # Linux / macOS
   setx OPENAI_API_KEY "your_api_key_here"    # Windows (restart terminal)
   ```
5. **Run the Streamlit app**:
   ```bash
   streamlit run app.py
   ```

## Notes
- This project uses the OpenAI API — billing may apply depending on API usage.
- If you prefer open-source models (no key), you can swap the API calls to a Hugging Face inference endpoint or use local models via `transformers` (requires more setup).

## How to cite in your resume / GitHub
- Add a short description and a link to your repo: *“Built an AI Text Summarizer using OpenAI GPT-3.5 with Streamlit — supports summarization, insight extraction, and tone modification.”*

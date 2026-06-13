# GENIE-5 Streamlit Prototype

GENIE-5 is a personalized adaptive learning prototype for Xiwen, built as a two-column "Cosmic Theatre" Streamlit app.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

Optional OpenAI integration:

```bash
export OPENAI_API_KEY="your_api_key"
export GENIE_CHAT_MODEL="gpt-4.1-mini"
export GENIE_TRANSCRIBE_MODEL="whisper-1"
streamlit run app.py
```

Without an API key, the app runs in local demo mode so the interface and learning loop can still be tested.

## Files

- `app.py` - Streamlit UI and session flow.
- `genie_engine.py` - Socratic tutor engine, OpenAI integration, and refusal guardrails.
- `learning_state.py` - Micro-quest state, sentence bricks, mind-map data, and mastery logic.
- `telemetry.py` - Parent telemetry model and adaptive pacing/tone profile.

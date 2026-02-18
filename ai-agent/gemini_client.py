"""Gemini API client with configurable model selection."""
import google.generativeai as genai
from config import GEMINI_API_KEY, DEFAULT_GEMINI_MODEL, GEMINI_MODELS

# Configure once at import
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

_current_model_name = DEFAULT_GEMINI_MODEL


def get_available_models():
    """Return list of available model names for the UI."""
    return list(GEMINI_MODELS)


def set_model(model_name: str) -> bool:
    """Set the active Gemini model. Returns True if valid."""
    global _current_model_name
    if model_name in GEMINI_MODELS:
        _current_model_name = model_name
        return True
    return False


def get_model() -> str:
    """Get the currently selected model name."""
    return _current_model_name


def _history_to_gemini(messages: list) -> list:
    """Convert [{role, content}, ...] to Gemini chat history format."""
    out = []
    for m in messages:
        role = "user" if m.get("role") == "user" else "model"
        text = m.get("content", "")
        out.append({"role": role, "parts": [{"text": text}]})
    return out


def chat(
    user_message: str,
    system_instruction: str = "",
    history: list | None = None,
) -> str:
    """
    Send a message to Gemini and return the reply.
    history: list of {role: "user"|"assistant", content: str} for multi-turn context.
    """
    if not GEMINI_API_KEY:
        return "Error: GEMINI_API_KEY is not set. Add it to your .env file."

    try:
        model = genai.GenerativeModel(
            _current_model_name,
            system_instruction=system_instruction or "You are a helpful, friendly AI assistant.",
        )
        if history:
            gemini_history = _history_to_gemini(history)
            chat_session = model.start_chat(history=gemini_history)
            response = chat_session.send_message(user_message)
        else:
            response = model.generate_content(user_message)
        if response.text:
            return response.text.strip()
        return "I couldn't generate a response for that."
    except Exception as e:
        return f"Error from Gemini: {str(e)}"

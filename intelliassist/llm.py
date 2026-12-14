"""Gemini client with model fallback."""
import google.generativeai as genai

from intelliassist import config
from intelliassist.guardrails import friendly_error


def ask_gemini(prompt_text: str) -> str:
    """Resilient Gemini API caller."""
    if not config.API_KEY:
        return "⚠️ Error: GEMINI_API_KEY not configured in .env."

    genai.configure(api_key=config.API_KEY)

    for model_name in config.GEMINI_MODELS:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt_text, request_options={"timeout": config.REQUEST_TIMEOUT_SECONDS})
            if response and response.text:
                return response.text
        except Exception:
            continue

    last_error = None
    try:
        for m in genai.list_models():
            if "generateContent" not in m.supported_generation_methods:
                continue
            if any(marker in m.name for marker in config.NON_TEXT_MODEL_MARKERS):
                continue
            try:
                model = genai.GenerativeModel(m.name)
                response = model.generate_content(prompt_text, request_options={"timeout": config.REQUEST_TIMEOUT_SECONDS})
                if response and response.text:
                    return response.text
            except Exception as e:
                last_error = e
                continue
    except Exception as e:
        return friendly_error(e)

    if last_error is not None:
        return friendly_error(last_error)
    return "⚠️ No active Gemini model is available for this API key."

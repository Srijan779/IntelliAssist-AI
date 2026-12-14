"""Gemini client with model fallback, per-call timeout and an overall time budget."""
import time

import google.generativeai as genai

from intelliassist import config
from intelliassist.guardrails import friendly_error, logger

TIMEOUT_REPLY = "⚠️ The AI service took too long to respond. Please try again."


def _try_model(model_name, prompt_text, deadline):
    remaining = deadline - time.time()
    if remaining < 3:
        raise TimeoutError("LLM time budget exhausted")
    model = genai.GenerativeModel(model_name, generation_config={"temperature": config.TEMPERATURE})
    response = model.generate_content(
        prompt_text,
        request_options={"timeout": min(config.REQUEST_TIMEOUT_SECONDS, remaining)},
    )
    # .text raises if the reply was blocked or empty; treat that as "try the next model"
    return response.text


def _candidate_models():
    yield from config.GEMINI_MODELS
    try:
        for m in genai.list_models():
            if "generateContent" not in m.supported_generation_methods:
                continue
            if any(marker in m.name for marker in config.NON_TEXT_MODEL_MARKERS):
                continue
            if m.name.removeprefix("models/") in config.GEMINI_MODELS:
                continue
            yield m.name
    except Exception as exc:
        logger.warning("Could not list Gemini models: %s", exc)


def ask_gemini(prompt_text: str) -> str:
    """Resilient Gemini API caller. Always returns text (an answer or a friendly error)."""
    if not config.API_KEY:
        return "⚠️ Error: GEMINI_API_KEY not configured in .env."

    genai.configure(api_key=config.API_KEY)
    deadline = time.time() + config.TOTAL_LLM_BUDGET_SECONDS
    last_error = None

    for model_name in _candidate_models():
        try:
            text = _try_model(model_name, prompt_text, deadline)
            if text and text.strip():
                return text
        except TimeoutError:
            return TIMEOUT_REPLY
        except Exception as exc:
            last_error = exc
            logger.warning("Model %s failed: %s", model_name, exc)

    if last_error is not None:
        return friendly_error(last_error)
    return "⚠️ No active Gemini model is available for this API key."

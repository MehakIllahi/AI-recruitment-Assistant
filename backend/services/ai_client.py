"""
Centralized AI call helper.

Every AI call in the app should go through call_ai() / call_ai_json()
instead of hitting a specific provider's SDK directly. This guarantees the
same provider order and failover behavior everywhere:

    1. Groq   (fast, cheap - tried first)
    2. Gemini (fallback if Groq fails / rate-limited / no key)
    3. OpenAI (final fallback)

If all three fail, call_ai() raises; call_ai_json() instead returns the
provided `default` (or {}) so callers can degrade gracefully instead of
crashing a request.
"""

import os
import json
import time

from dotenv import load_dotenv

import google.generativeai as genai
from groq import Groq
from openai import OpenAI

load_dotenv()

# ============================
# API Keys / Clients
# ============================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

gemini_model = None
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    gemini_model = genai.GenerativeModel(GEMINI_MODEL_NAME)

openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None


# ============================
# Per-provider callers
# ============================

def _call_groq(prompt: str, temperature: float) -> str:
    if not groq_client:
        raise RuntimeError("GROQ_API_KEY not configured")

    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        temperature=temperature,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content or ""


def _call_gemini(prompt: str, temperature: float) -> str:
    if not gemini_model:
        raise RuntimeError("GEMINI_API_KEY not configured")

    response = gemini_model.generate_content(
        prompt,
        generation_config={"temperature": temperature},
    )
    return response.text or ""


def _call_openai(prompt: str, temperature: float) -> str:
    if not openai_client:
        raise RuntimeError("OPENAI_API_KEY not configured")

    response = openai_client.chat.completions.create(
        model=OPENAI_MODEL,
        temperature=temperature,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content or ""


_PROVIDERS = [
    ("Groq", _call_groq),
    ("Gemini", _call_gemini),
    ("OpenAI", _call_openai),
]


# ============================
# Public API
# ============================

def call_ai(prompt: str, temperature: float = 0.2) -> str:
    """
    Try Groq, then Gemini, then OpenAI, in that order.
    Returns the first non-empty response. Raises RuntimeError if every
    provider fails (missing key, rate limit, network error, etc).
    """

    last_error = None

    for name, fn in _PROVIDERS:
        try:
            text = fn(prompt, temperature)
            if text and text.strip():
                return text
            last_error = RuntimeError(f"{name} returned an empty response")
        except Exception as e:
            print(f"[AI] {name} failed: {e}")
            last_error = e
            time.sleep(0.5)

    raise RuntimeError(f"All AI providers failed. Last error: {last_error}")


def _clean_json_text(text: str) -> str:
    text = text.replace("```json", "").replace("```", "").strip()
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end != -1:
        text = text[start:end + 1]
    return text


def call_ai_json(prompt: str, temperature: float = 0.2, default=None):
    """
    Same provider fallback as call_ai(), but parses the response as JSON.
    Never raises - on total failure (all providers down) or invalid JSON,
    returns `default` (or {} if not given) so callers can degrade
    gracefully instead of crashing the request.
    """

    try:
        text = call_ai(prompt, temperature)
    except Exception as e:
        print("[AI] call_ai_json: all providers failed:", e)
        return default if default is not None else {}

    cleaned = _clean_json_text(text)

    try:
        return json.loads(cleaned)
    except Exception as e:
        print("[AI] call_ai_json: JSON parse failed:", e, "raw:", cleaned[:300])
        return default if default is not None else {}

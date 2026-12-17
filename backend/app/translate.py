"""Translate client questions into the client's language with the AI (Sarvam first).

Questions stay deterministic in English; translation is an optional, clearly
labelled step. If the AI fails, the caller keeps the English questions.
"""
import re
from typing import Callable

from .language import LANGUAGES
from .llm import LLMError, chat_json

STYLE = {
    "ta": "Tamil, in Tamil script. Polite, simple, natural for a WhatsApp message to a client.",
    "hi": "Hindi, in Devanagari script. Polite, simple, natural for a WhatsApp message to a client.",
    "tanglish": "Tanglish: Tamil written in English (Latin) letters, mixed with common English words, "
                "the way people chat on WhatsApp in Tamil Nadu. Polite.",
    "hinglish": "Hinglish: Hindi written in English (Latin) letters, mixed with common English words, "
                "the way people chat on WhatsApp in North India. Polite.",
}


class TranslateError(Exception):
    """status is the HTTP code the API should return: 400 bad input, 503 AI down, 502 bad AI output."""
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


def translate_lines(lines: list[str], target: str,
                    llm: Callable[[list[dict]], tuple[dict, str]] | None = None) -> dict:
    if target == "en":
        return {"lines": lines, "provider": None, "language": LANGUAGES["en"]}
    if target not in STYLE:
        raise TranslateError("Unsupported language.")
    if not lines or len(lines) > 20:
        raise TranslateError("Send between 1 and 20 lines.")
    system = (f"Translate each line into {STYLE[target]} "
              "Keep the meaning exactly; do not add or remove questions or details. "
              "Keep any text inside quotation marks (the client's own words) unchanged. "
              "Keep numbers, names, dates and prices unchanged. "
              f"Return JSON: {{\"lines\": [...]}} with exactly {len(lines)} strings in the same order.")
    user = "\n".join(f"{i + 1}. {line}" for i, line in enumerate(lines))
    call = llm or (lambda msgs: chat_json(msgs))
    try:
        data, provider = call([{"role": "system", "content": system}, {"role": "user", "content": user}])
    except LLMError as e:
        raise TranslateError("The AI service is unavailable, so the questions stay in English.", status=503) from e
    out = data.get("lines") if isinstance(data, dict) else None
    if not isinstance(out, list) or len(out) != len(lines) or not all(isinstance(x, str) and x.strip() for x in out):
        raise TranslateError("The translation came back incomplete, so the questions stay in English.", status=502)
    # strip any "1. " numbering the model may have copied
    out = [re.sub(r"^\s*\d+[.)]\s*", "", x).strip() for x in out]
    return {"lines": out, "provider": provider, "language": LANGUAGES[target]}

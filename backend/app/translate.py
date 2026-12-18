"""Translate client questions with Sarvam's Translate API (model mayura:v1).

Questions stay deterministic in English; translation is an optional, clearly
labelled step. Code checks every translation before it is shown:
- the client's quoted words are swapped for placeholders ([1], [2], ...) and
  put back afterwards, so they are never translated. (Letters such as QX1 get
  spelled out in Tamil/Hindi script; bracketed digits come back unchanged.)
- each line is retried once if the API call fails;
- a line whose placeholder went missing stays in English;
- the whole translation is refused if more than half the lines came back
  unchanged, or if Tamil/Hindi output contains no Tamil/Hindi script.
On refusal or any API error the caller keeps the English questions.
"""
import json
import os
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from typing import Callable

from .language import LANGUAGES

TRANSLATE_URL = "https://api.sarvam.ai/translate"
MODEL = "mayura:v1"
MAX_INPUT = 1000          # Mayura's limit per request
MAX_WORKERS = 5
TIMEOUT = float(os.getenv("TRANSLATE_TIMEOUT_SECONDS", "20"))

# Request settings per target (see docs.sarvam.ai, Translate API)
TARGETS = {
    "ta": {"target_language_code": "ta-IN", "mode": "modern-colloquial", "output_script": "fully-native"},
    "hi": {"target_language_code": "hi-IN", "mode": "modern-colloquial", "output_script": "fully-native"},
    "tanglish": {"target_language_code": "ta-IN", "mode": "code-mixed", "output_script": "roman"},
    "hinglish": {"target_language_code": "hi-IN", "mode": "code-mixed", "output_script": "roman"},
}
NATIVE_SCRIPT = {"ta": re.compile(r"[஀-௿]"), "hi": re.compile(r"[ऀ-ॿ]")}
QUOTE_RE = re.compile(r'"[^"\n]+"|“[^”\n]+”')
PLACEHOLDER_RE = re.compile(r"\[(\d+)\]")
UNAVAILABLE = "The translation service is unavailable, so the questions stay in English."


class TranslateError(Exception):
    """status is the HTTP code the API should return: 400 bad input, 503 AI down, 502 bad AI output."""
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


def protect_quotes(line: str) -> tuple[str, list[str]]:
    """Replace each "quoted phrase" with [1], [2], ... Returns (text, originals)."""
    quotes: list[str] = []

    def swap(m):
        quotes.append(m.group(0))
        return f"[{len(quotes)}]"
    return QUOTE_RE.sub(swap, line), quotes


def restore_quotes(text: str, quotes: list[str]) -> str | None:
    """Put the quotes back. None if any placeholder is missing or doubled."""
    found = [int(n) for n in PLACEHOLDER_RE.findall(text)]
    if sorted(found) != list(range(1, len(quotes) + 1)):
        return None
    return PLACEHOLDER_RE.sub(lambda m: quotes[int(m.group(1)) - 1], text)


def call_sarvam(payload: dict) -> str:
    key = os.getenv("SARVAM_API_KEY")
    if not key:
        raise TranslateError(UNAVAILABLE, status=503)
    req = urllib.request.Request(TRANSLATE_URL, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "api-subscription-key": key})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            data = json.loads(r.read().decode())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):  # HTTPError is a URLError
        raise TranslateError(UNAVAILABLE, status=503) from None
    text = data.get("translated_text") if isinstance(data, dict) else None
    if not isinstance(text, str) or not text.strip():
        raise TranslateError("The translation came back empty, so the questions stay in English.", status=502)
    return text


def translate_lines(lines: list[str], target: str, post: Callable[[dict], str] | None = None) -> dict:
    """post(payload) -> translated_text; defaults to the real Sarvam API (tests pass a fake)."""
    if target == "en":
        return {"lines": lines, "provider": None, "language": LANGUAGES["en"], "kept_english": 0}
    if target not in TARGETS:
        raise TranslateError("Unsupported language.")
    if not lines or len(lines) > 20:
        raise TranslateError("Send between 1 and 20 lines.")
    if any(len(x) > MAX_INPUT for x in lines):
        raise TranslateError(f"Each line must be at most {MAX_INPUT} characters.")
    post = post or call_sarvam
    protected = [protect_quotes(line) for line in lines]

    def one(text: str) -> str:
        if not text.strip():
            return text
        payload = {"input": text, "source_language_code": "en-IN", "model": MODEL, **TARGETS[target]}
        try:
            return post(payload)
        except TranslateError:
            return post(payload)  # one retry: busy moments (e.g. rate limits) usually pass

    try:
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
            translated = list(pool.map(one, [p[0] for p in protected]))
    except TranslateError:
        raise
    except Exception:  # anything unexpected from the HTTP layer: keep English
        raise TranslateError(UNAVAILABLE, status=503) from None

    out, kept = [], 0
    for original, (_, quotes), text in zip(lines, protected, translated):
        restored = restore_quotes(text.strip(), quotes)
        if restored is None:  # the client's words could not be put back safely
            out.append(original)
            kept += 1
        else:
            out.append(restored)

    unchanged = sum(a.strip().lower() == b.strip().lower() for a, b in zip(lines, out))
    if unchanged * 2 > len(lines):
        raise TranslateError("The translation came back mostly unchanged, so the questions stay in English.", status=502)
    script = NATIVE_SCRIPT.get(target)
    if script and not any(script.search(x) for x in out):
        raise TranslateError(f"The translation contained no {LANGUAGES[target]} script, so the questions stay in English.",
                             status=502)
    return {"lines": out, "provider": "sarvam-translate", "language": LANGUAGES[target], "kept_english": kept}

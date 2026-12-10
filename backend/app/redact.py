"""Mask personal details before any text leaves the server.

Emails, phone numbers and links are replaced with numbered placeholders
such as [EMAIL_1]. The masked text is what the AI model sees and what the
verifier checks quotes against.
"""
import re

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
URL_RE = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
# 10+ digit phone numbers, optional +country code, spaces or dashes allowed
PHONE_RE = re.compile(r"(?<![\w])(?:\+?\d{1,3}[\s-]?)?(?:\d[\s-]?){9,12}\d(?![\w])")


def redact(text: str) -> tuple[str, dict]:
    counts = {"EMAIL": 0, "LINK": 0, "PHONE": 0}

    def sub(kind, pattern, s):
        def repl(_m):
            counts[kind] += 1
            return f"[{kind}_{counts[kind]}]"
        return pattern.sub(repl, s)

    out = sub("EMAIL", EMAIL_RE, text)
    out = sub("LINK", URL_RE, out)
    out = sub("PHONE", PHONE_RE, out)
    return out, {k: v for k, v in counts.items() if v}

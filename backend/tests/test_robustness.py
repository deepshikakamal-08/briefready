"""Inputs judges are likely to try. Fake LLM, so no API key or network is needed."""
import asyncio
import json

import pytest

from app.llm import LLMError
from app.main import BAD_INPUT, friendly_validation_error
from app.pipeline import MAX_CHARS, NOT_A_REQUEST, InputError, review

OK = "Need a simple website for my bakery with an order form. "


def fake_llm(items=()):
    return lambda _text: ({"project_type": "website", "items": list(items)}, "fake")


@pytest.mark.parametrize("text", ["", "   \n\t  ", "hi"])
def test_empty_or_too_short_is_refused(text):
    with pytest.raises(InputError):
        review(text, llm=fake_llm())


@pytest.mark.parametrize("text", [
    "\U0001F600" * 8 + " " + "\U0001F525" * 6,                                     # only emojis
    "1234567890 98765 4321",                                                       # only numbers
    "websitewebsitewebsite",                                                       # one word
    "logo please !!!!!!!!!!",                                                      # two words
])
def test_text_without_three_real_words_is_not_a_request(text):
    with pytest.raises(InputError) as e:
        review(text, llm=fake_llm())
    assert str(e.value) == NOT_A_REQUEST


def test_tamil_and_hindi_words_count_as_words():
    review("எனக்கு ஒரு வலைத்தளம் வேண்டும்", llm=fake_llm())   # must not raise
    review("मुझे एक वेबसाइट चाहिए", llm=fake_llm())


def test_exactly_5000_characters_is_accepted_and_5001_is_refused():
    text = (OK * 100)[:MAX_CHARS]
    assert len(text) == 5000
    assert review(text, llm=fake_llm())["text"] == text.strip()
    with pytest.raises(InputError):
        review(text + "x", llm=fake_llm())


def test_html_and_script_tags_are_kept_as_plain_text():
    text = 'Need a <b>website</b> for my shop <script>alert("x")</script> with <img src=x onerror=alert(1)> photos.'
    r = review(text, llm=fake_llm())
    # the API returns the text unchanged; the page escapes it (esc() in app.js) so it is shown, never run
    assert r["text"] == text


def test_pasted_email_with_signature_and_links_is_masked():
    text = ("Hi,\n\nWe need a 5 page website for our clinic by 20 January.\n\n"
            "Thanks,\nDr. Priya\nCity Dental | +91 98765 43210 | priya@citydental.in\n"
            "https://citydental.in | www.instagram.com/citydental\n"
            "Sent from my iPhone")
    r = review(text, llm=fake_llm([{"field": "pages", "value": "5 pages", "status": "confirmed", "quote": "5 page website"}]))
    assert r["redactions"] == {"EMAIL": 1, "LINK": 2, "PHONE": 1}
    assert "priya@" not in r["text"] and "98765" not in r["text"] and "https://" not in r["text"]
    assert any(i["status"] == "confirmed" and i["field"] == "pages" for i in r["items"])


def test_empty_reply_is_ignored():
    a = review(OK, llm=fake_llm())
    b = review(OK, llm=fake_llm(), reply="   ")
    assert a["text"] == b["text"]


def test_ai_failure_gives_limited_mode_not_an_error():
    def down(_t):
        raise LLMError("timeout")
    r = review(OK, llm=down)
    assert r["mode"] != "ai" and r["notice"]


def test_too_long_body_gets_one_plain_sentence():
    resp = asyncio.run(friendly_validation_error(None, None))
    assert resp.status_code == 422
    assert json.loads(resp.body) == {"detail": BAD_INPUT}

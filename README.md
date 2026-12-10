# BriefReady

**Paste a vague client request. Get an editable brief that shows what is Confirmed, Unclear and Missing, with the client's own words quoted. Nothing is guessed.**

*A requirements auditor for freelancers: every line of the brief comes with a receipt from the client's own words.*

🔗 **Live demo:** `<add your Render link>` · Team **Zero Downtime**

---

## What it does

1. Paste one client request (WhatsApp or email; English, Tamil, Hindi, Tanglish or Hinglish).
2. Phone numbers, emails and links are masked before anything leaves the server.
3. The **Review** tab labels every point **Confirmed**, **Unclear** or **Missing**, and highlights the source phrase in the original text.
4. The **Brief** tab is an editable brief + deliverables checklist built **only from Confirmed items**; everything else says *To be confirmed*.
5. The **Client questions** tab gives a short list ranked by dispute risk, ready to copy as a WhatsApp message or email.

## Architecture: the AI proposes, code decides

```
Paste → Guard & mask → Rule layer (vague words, dates) → Project-type checklist
      → Sarvam-105B extraction (JSON schema: field, value, status, exact quote)
      → VERIFIER (deterministic) → Review · Brief · Questions
```

| Step | File | What it does |
|---|---|---|
| Mask | `backend/app/redact.py` | Replaces emails, phones, links with `[EMAIL_1]` etc. |
| Rules | `backend/app/rules.py` | Vague-term list (EN, Tanglish, Hinglish, Tamil and Hindi script) and explicit-date detection |
| Checklists | `backend/app/checklists.py` | Required fields per project type (website, app, design, video, social, writing, dashboard, general) with dispute-risk weights |
| Extraction | `backend/app/llm.py` | Sarvam API (`sarvam-105b`, JSON-schema output, temperature 0); one retry; optional OpenAI-compatible backup |
| **Verifier** | `backend/app/verifier.py` | **Quote must exist in the request (exact or fuzzy ≥ 90) or the item is rejected.** Numbers/dates in a value must appear in its quote, otherwise it is downgraded to Unclear. Vague words force Unclear. Missing = checklist fields with no verified item. |
| Questions | `backend/app/questions.py` | Deterministic templates, ranked by risk (deadline, scope, budget first) |
| Brief | `backend/app/brief.py` | Fields filled only from Confirmed items; deliverables checklist |
| API + site | `backend/app/main.py`, `backend/app/static/` | FastAPI serves `/api/review` and the single-page site |

### Reliability: it never breaks
Sarvam → retry → backup LLM (if configured) → **rule-only mode** (vague words, explicit dates and missing decisions, with a clear notice). Errors 402/429/503 and timeouts are all handled.

### Main technical decisions
- **Deterministic verifier over prompt engineering.** Our Round 1 baseline showed general chatbots add 0.5 to 10.8 unstated details per brief depending on the tool, and even a careful prompt still let 2 of 12 briefs state assumptions as facts. So we never trust the model's output directly: every shown item has a quote verified in code.
- **Missing is computed, not generated.** The model cannot "decide" something is missing; code compares verified items with the checklist.
- **Single service.** We serve the frontend from FastAPI (plain HTML/CSS/JS, no build step) instead of a separate React/Vercel deploy: one link, no CORS, fewer moving parts, faster to make reliable. (Change from the Round 1 plan, made for reliability.)
- **No database.** Nothing is stored; request text is never logged.

## Run locally

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate   |   macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then put your SARVAM_API_KEY in .env
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000

Tests (no API key needed, they use a fake model):
```bash
cd backend && python -m pytest -q
```
Evaluation on the test set:
```bash
python eval/run_eval.py          # with the real model
python eval/run_eval.py --rules  # rule-only mode
```

## Deploy (Render, free)
1. Push this repo to GitHub.
2. Render → **New → Blueprint** → pick the repo (uses `render.yaml`).
3. Set `SARVAM_API_KEY` in the service's Environment tab.
4. Open the URL. The free tier sleeps when idle; the first request can take up to a minute, and the page says so.

## APIs, models, libraries and services
- **Sarvam AI API**, model `sarvam-105b`: requirement extraction (structured JSON output).
- Optional backup: any OpenAI-compatible chat API (configured by env vars; disclose if used).
- Python: FastAPI, Uvicorn, Pydantic, rapidfuzz, python-dotenv, pytest.
- Frontend: plain HTML, CSS and JavaScript (no framework).
- Hosting: Render.
- No datasets or templates beyond the team-written test requests in `eval/testset.json`.

## Privacy, security and human oversight
- Contacts masked before the API call; no storage, no accounts, no request logging.
- API key stays on the server (`.env`, never committed).
- Input limited to 5,000 characters.
- The freelancer edits everything; nothing is sent to the client automatically.
- Accessibility: labels use text + icons (not colour alone), keyboard-focusable highlights, responsive layout.

## Known limitations
- Text only (no voice notes or images).
- Labels can occasionally be wrong; every item shows its source quote so the user can check.
- Rule-only mode cannot confirm features; it flags vague words, explicit dates and missing decisions.

## AI assistance disclosure
Significant parts of the code were drafted with an AI coding assistant (Claude) during the build window and reviewed, tested and adapted by the team.

## Team contributions
| Member | Contribution |
|---|---|
| Deepshika K (lead) | _fill in_ |
| Lacsita K A | _fill in_ |
| V Jeevabharathi | _fill in_ |
| S Kaviya | _fill in_ |

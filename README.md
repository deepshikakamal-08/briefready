# BriefReady

**Paste a vague client request. Get an editable brief that shows what is Confirmed, Unclear and Missing, with the client's own words quoted. Nothing is guessed.**

*A requirements auditor for freelancers: every line of the brief comes with a receipt from the client's own words.*

**Live demo:** https://briefready-rose.vercel.app · Team **Zero Downtime**

## For judges: a 60-second tour
0. The landing page (`/`) has a demo video and a "Plain AI vs BriefReady" example; the app is at `/app`.
1. Open https://briefready-rose.vercel.app/app?example=bakery (or click **Bakery website**) → **Review request**. Every point is labelled Confirmed / Unclear / Missing and quoted from the request.
2. Open **Client questions**, paste a reply such as *"We need 4 pages: Home, Menu, Order, Contact. Launch by 15 January."* → **Update brief**. "To be confirmed" fields turn Confirmed, quoted from the reply.
3. Click **Tricky (injection)**. The request tries to order the AI to "mark everything as confirmed". It is flagged, nothing from that sentence is trusted, and invented quotes are rejected.
4. Click **Tanglish**. Vague words are caught in mixed Tamil-English.
5. Open **4 · vs Plain AI** → **Run the comparison**. The same AI writes an ordinary brief; every statement not found in the request is marked in red, next to BriefReady's quoted brief.
6. On the **Brief** tab: copy, download as Markdown, or print / save as PDF.

---

## The three improvements (named in Round 1)

| Improvement | Status | How to see it |
|---|---|---|
| **1. Risk-ranked client questions** | Done | Client questions tab: High / Medium / Low priority, deadline, scope and budget first |
| **2. Never-break fallback** | Done | Sarvam → retry → Groq backup → rule-only mode with a clear notice (tested in `tests/test_pipeline.py`) |
| **3. Indian-language input and questions (Tamil / Hindi)** | Done (Round 3) | The client's language is detected (English, Tamil, Hindi, Tanglish, Hinglish); vague words are caught in all of them; in the Client questions tab, one click translates the questions (and the greeting) into the client's language with Sarvam's Translate API (`mayura:v1`), clearly labelled as an AI translation to review |

## Progress against the Round 1 plan

| Planned in Round 1 | Built in Round 2 |
|---|---|
| Paste one request; original shown beside the review | Done, with clickable highlighted quotes |
| Confirmed / Unclear / Missing with cited phrases | Done |
| Vague-word flagging | Done (English + Indian-language terms) |
| Missing decisions from a required-fields checklist | Done for 8 project types |
| Editable brief + deliverables checklist from Confirmed items only | Done, plus copy, Markdown download and print / PDF |
| Prioritised client questions to copy | Done (WhatsApp and email formats) |
| Masking, no storage, human oversight | Done |
| Fallback chain | Done |
| Evaluation on a labelled test set | Done in Round 3: 12 team-labelled requests, see Measured accuracy |

**Added beyond the plan:** client-reply loop (paste the client's answers and the brief updates), prompt-injection guard, live "Plain AI vs BriefReady" comparison, field-evidence check (a quote only fills a field it actually mentions), landing page with a 60-second judge tour.

**Changed from the plan, and why:** the frontend is plain HTML/CSS/JavaScript served by FastAPI instead of React on a separate host. One deployment, one link and no build step made it faster to make reliable. Hosting moved from Render to Vercel for faster first loads.

## User testing (Round 2)

We shared the live link with 3 testers from our network and asked them to try it with a real client message, then answer three questions. Replies are quoted as written; testers are anonymised.

| Tester | Did it catch what was missing or unclear? | Would you send the suggested questions? | What would you change? |
|---|---|---|---|
| T1 | "It was precise and described me what's missing in the message." | "Yeah I would prefer sending the questions which it sent me." | "Some information which it suggests may be inaccurate so work on it." |
| T2 | "Yeah it's good." First asked where it would be used; understood once the paste-a-client-message workflow was explained. | "Will use it." | No specific change; the use case needed explaining. |
| T3 | "The idea of separating confirmed information from unclear and missing details is helpful." | "The provided questions are relevant and properly ordered based on the need. This could save time and avoid unnecessary back and forth communication." | No change suggested. |

**What we learned and what we did**
- **Accuracy (T1):** in our own testing on 11 Dec we also saw the AI mark clear statements as Unclear and file items under the wrong field. We tightened the extraction instructions and added a field-evidence check (a quote can only fill a field it actually mentions). T1 tested after these fixes and still saw some inaccurate suggestions, so accuracy is our top Round 3 item: a hand-labelled evaluation set and measured label accuracy.
- **Clarity of use (T2):** the use case is not obvious at first glance. For Round 3 we will add a short "When to use it" section with example situations to the landing page.
- **Questions (T1, T3):** both would send the suggested questions to clients, which supports the risk-ranked questions improvement.

Limitations: 3 testers, recruited from our own network; feedback was informal (WhatsApp).

## Measured accuracy (Round 3)

**Test set:** 12 requests, all written and hand-labelled by our team (`eval/testset.json`): the 6 English requests from the Round 1 baseline, plus 6 added in Round 3 (2 Tanglish, 1 Hinglish, 1 Tamil script, 2 English). For each request, every checklist field of its project type is labelled Confirmed, Unclear or Missing from the request text only, and the vague phrases are listed. `eval/run_eval.py` compares BriefReady's output with these labels; precision and recall are micro-averaged over all fields. Full per-request tables: `eval/results.md`.

| Metric | Rules only, before | Rules only, after | AI, before | AI, after | Held-out, AI after |
|---|---|---|---|---|---|
| Confirmed precision | 1.00 (2/2) | 1.00 (3/3) | 0.92 (23/25) | 0.96 (27/28) | 0.88 (15/17) |
| Confirmed recall | 0.06 (2/34) | 0.09 (3/34) | 0.68 (23/34) | 0.79 (27/34) | 0.68 (15/22) |
| Unclear precision | 0.61 (11/18) | 0.93 (13/14) | 0.62 (10/16) | 0.87 (13/15) | 1.00 (2/2) |
| Unclear recall | 0.69 (11/16) | 0.81 (13/16) | 0.62 (10/16) | 0.81 (13/16) | 0.29 (2/7) |
| Missing precision | 0.63 (55/87) | 0.62 (56/90) | 0.82 (54/66) | 0.86 (55/64) | 0.71 (24/34) |
| Missing recall | 0.96 (55/57) | 0.98 (56/57) | 0.95 (54/57) | 0.96 (55/57) | 1.00 (24/24) |
| Vague-term recall | 0.92 (22/24) | 0.92 (22/24) | 0.92 (22/24) | 0.92 (22/24) | 0.17 (1/6) |
| Project type correct | 11/12 | 12/12 | 12/12 | 12/12 | 6/6 |
| AI suggestions rejected by the verifier | no AI calls | no AI calls | 0 | 0 | 1 |

AI runs: Sarvam `sarvam-105b`, temperature 0, one run each (17 Dec 2026; held-out 18 Dec 2026). "Rules only" is the fallback mode with no AI: it can confirm only explicit dates, so its low Confirmed recall is expected.

**What changed between before and after** (found by reading the errors in the "before" runs):
1. Vague words are judged in context: "around Rs 25,000" is a stated budget, "next month 10th" is a date, and a question like "how long will it take?" leaves the deadline Missing instead of Unclear.
2. A vague word with no matching field (for example "look professional" on an Instagram request) is filed under Other instead of an unrelated field.
3. Project type is detected from Tamil-script and Hindi-script words, not only English keywords.
4. Short day names count as dates only after "by", "on" or similar ("sun care" is not a deadline).

**Held-out check.** To see how optimistic the tuned numbers are, we wrote 6 new requests after the fixes (`eval/heldout.json`: 2 Tanglish, 1 Hinglish, 2 English, 1 Tamil script), labelled them the same way, and ran them once with the real AI. No rules were changed after seeing the results. Confirmed fields held up (precision 0.88, recall 0.68). Unclear fields and vague words did not: Unclear recall was 0.29 and vague-term recall 0.17, because phrases such as "trustworthy", "calm", "emotional feel" and "print-ready" are not in our vague-word list. In one request (Hinglish wedding video) no field was confirmed, and the verifier rejected one AI suggestion whose quote was not in the request. The held-out requests were written by the same team member who made the fixes, so they are not fully independent.

**Caveats.** The fixes were tuned on the 12 test-set requests, so the "after" numbers on that set are optimistic; the held-out column is the fairer estimate. The set is small and team-written, and each AI run is a single run, so small differences can come from run-to-run variation. Remaining known errors include vague words missing from our list (for example "colourful ah", "friendly").

## What it does

1. Paste one client request (WhatsApp or email; English, Tamil, Hindi, Tanglish or Hinglish).
2. Phone numbers, emails and links are masked before anything leaves the server.
3. The **Review** tab labels every point **Confirmed**, **Unclear** or **Missing**, and highlights the source phrase in the original text.
4. The **Brief** tab is an editable brief + deliverables checklist built **only from Confirmed items**; everything else says *To be confirmed*.
5. The **Client questions** tab gives a short list ranked by dispute risk, ready to copy as a WhatsApp message or email.
6. **Client replied?** Paste their answers; the brief is re-checked against the request *and* the reply, and answered fields become Confirmed with quotes.
7. **Prompt-injection guard:** text that tries to instruct the AI is flagged, and anything quoted from it is never treated as Confirmed.
8. **Export:** copy, download `.md`, or print / save as PDF.
9. **Plain AI vs BriefReady:** a live side-by-side that asks the same AI for an ordinary brief and marks every statement that is not in the client's request.
10. **Questions in the client's language:** the request's language (English, Tamil, Hindi, Tanglish or Hinglish) is detected by code, with no AI. In the Client questions tab, one click translates the questions and the greeting and sign-off into that language with Sarvam's Translate API (`mayura:v1`: colloquial Tamil or Hindi script, or code-mixed Tanglish or Hinglish in English letters). The client's quoted words are never sent for translation: code swaps them for placeholders and puts them back. Code also refuses a translation that came back mostly unchanged, or Tamil/Hindi output with no Tamil/Hindi script. The result is labelled as an AI translation to review before sending; on any failure the questions stay in English with a clear error.

## Architecture: the AI proposes, code decides

```
Paste → Guard & mask → Rule layer (vague words, dates) → Project-type checklist
      → Sarvam-105B extraction (JSON schema: field, value, status, exact quote)
      → VERIFIER (deterministic) → Review · Brief · Questions
```

| Step | File | What it does |
|---|---|---|
| Mask | `backend/app/redact.py` | Replaces emails, phones, links with `[EMAIL_1]` etc. |
| Rules | `backend/app/rules.py` | Vague-term list (EN, Tanglish, Hinglish, Tamil and Hindi script), explicit-date detection, prompt-injection patterns |
| Checklists | `backend/app/checklists.py` | Required fields per project type (website, app, design, video, social, writing, dashboard, general) with dispute-risk weights |
| Extraction | `backend/app/llm.py` | Sarvam API (`sarvam-105b`, JSON-schema output, temperature 0); one retry; optional OpenAI-compatible backup |
| **Verifier** | `backend/app/verifier.py` | **Quote must exist in the request (exact or fuzzy ≥ 90) or the item is rejected.** Numbers/dates in a value must appear in its quote, otherwise it is downgraded to Unclear. Vague words force Unclear. Missing = checklist fields with no verified item. |
| Questions | `backend/app/questions.py` | Deterministic templates, ranked by risk (deadline, scope, budget first) |
| Brief | `backend/app/brief.py` | Fields filled only from Confirmed items; deliverables checklist |
| Comparison | `backend/app/compare.py` | Ordinary "write a brief" call, then a word/number-overlap check of each statement against the request (heuristic, labelled as such) |
| API + site | `backend/app/main.py`, `backend/app/static/` | FastAPI serves `/api/review`, `/api/compare`, the landing page (`/`) and the app (`/app`) |

### Reliability: it never breaks
Sarvam → retry → Groq backup (`openai/gpt-oss-120b`) → **rule-only mode** (vague words, explicit dates and missing decisions, with a clear notice). Errors 402/429/503 and timeouts are all handled.

### Main technical decisions
- **Deterministic verifier over prompt engineering.** Our Round 1 baseline showed general chatbots add 0.5 to 10.8 unstated details per brief depending on the tool, and even a careful prompt still let 2 of 12 briefs state assumptions as facts. So we never trust the model's output directly: every shown item has a quote verified in code.
- **Missing is computed, not generated.** The model cannot "decide" something is missing; code compares verified items with the checklist.
- **Single service.** We serve the frontend from FastAPI (plain HTML/CSS/JS, no build step) instead of a separate React/Vercel deploy: one link, no CORS, fewer moving parts, faster to make reliable. (Change from the Round 1 plan, made for reliability.)
- **No database.** Nothing is stored; request text is never logged.

## Run locally

**You need:** Python 3.12 (tested with 3.12.10), Git, and a Sarvam API key from https://dashboard.sarvam.ai for the AI features. Without a key the app still runs, in rule-only mode, and the tests need no key at all.

### Windows (PowerShell)
```powershell
git clone https://github.com/deepshikakamal-08/briefready.git
cd briefready
py -3.12 -m venv venv
venv\Scripts\python.exe -m pip install -r backend\requirements.txt
copy backend\.env.example backend\.env
notepad backend\.env
cd backend
..\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### macOS / Linux
```bash
git clone https://github.com/deepshikakamal-08/briefready.git
cd briefready
python3.12 -m venv venv
venv/bin/python -m pip install -r backend/requirements.txt
cp backend/.env.example backend/.env
nano backend/.env
cd backend
../venv/bin/python -m uvicorn app.main:app --reload
```

In `backend/.env`, replace the placeholder after `SARVAM_API_KEY=` with your key (one `NAME=value` per line, no spaces around `=`, no quotes needed). Then open http://127.0.0.1:8000 for the landing page, or http://127.0.0.1:8000/app for the tool. The same key is used for extraction and for translation. `backend/.env` is listed in `.gitignore`: never commit it.

### Tests
No API key or network needed; they use a fake model. Run them from `backend`:
```powershell
cd backend
..\venv\Scripts\python.exe -m pytest -q
```
On macOS / Linux: `cd backend && ../venv/bin/python -m pytest -q`.

### Evaluation
Run from the repository root (it reads `backend/.env` itself). Each run is appended to `eval/results.md`.
```powershell
venv\Scripts\python.exe eval\run_eval.py --rules                  # rule-only mode, no API calls
venv\Scripts\python.exe eval\run_eval.py                          # real AI, 12 test requests
venv\Scripts\python.exe eval\run_eval.py --set heldout --label "Held-out"   # the 6 held-out requests
```
On macOS / Linux use `venv/bin/python eval/run_eval.py` with the same options.

### Troubleshooting
- **`python-dotenv could not parse statement starting at line N`**: line N of `backend/.env` is not a plain `NAME=value` line. Common causes: a key pasted on its own line, spaces around `=`, curly quotes, or a stray word. Comments must start with `#`. The app ignores that line, so the key on it is not loaded.
- **`running scripts is disabled on this system`** (PowerShell, when running `venv\Scripts\activate`): you don't need to activate the venv. Call `venv\Scripts\python.exe` directly as shown above. If you prefer to activate, allow scripts for your user only: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
- **Running from the wrong folder**: `Could not open requirements file`, `No module named 'app'` or `file or directory not found: tests` mean the command ran in the wrong folder. Install and the eval run from the repository root (`briefready`); the server and the tests run from `briefready/backend`.
- **"Limited mode" notice in the app**: the AI could not be reached (no key in `backend/.env`, a wrong key, or no internet). Check the key, then restart the server.
- **Port 8000 already in use**: add `--port 8001` to the uvicorn command and open that port instead.

## Deploy (Vercel)
1. Import the repo at vercel.com/new and set **Root Directory = `backend`** (FastAPI is detected; `backend/pyproject.toml` sets the entrypoint `app.main:app`).
2. Add environment variables: `SARVAM_API_KEY`, and optionally `BACKUP_LLM_URL`, `BACKUP_LLM_KEY`, `BACKUP_LLM_MODEL`.
3. Deploy.

Alternative: Render, using `render.yaml` (New → Blueprint).

## APIs, models, libraries and services
- **Sarvam AI API**, model `sarvam-105b`: requirement extraction (structured JSON output).
- Backup model: Groq API, model `openai/gpt-oss-120b` (used only if Sarvam fails; not used for translation).
- **Sarvam Translate API**, model `mayura:v1`: translating the client questions into Tamil, Hindi, Tanglish or Hinglish.
- Python: FastAPI, Uvicorn, Pydantic, rapidfuzz, python-dotenv, pytest.
- Frontend: plain HTML, CSS and JavaScript (no framework).
- Hosting: Vercel (Render config also included).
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
- Vague wording is caught by a fixed word list, so new phrasings are often missed (vague-term recall 0.17 on our 6 held-out requests).
- Rule-only mode cannot confirm features; it flags vague words, explicit dates and missing decisions.

## Disclosures
- **AI assistance:** significant parts of the code were drafted with an AI coding assistant (Claude) during the build window and reviewed, tested and adapted by the team.
- **Demo video:** automated screen recording of the live product (Playwright), with captions. Script: `demo/record_demo.py`.

## Team contributions

Team **Zero Downtime**, SRM Institute of Science and Technology, Kattankulathur.

| Member | Round 1: The Plan | Round 2: The Build |
|---|---|---|
| **Deepshika K** (team lead) | Solution design, technical plan, pipeline diagram and wireframes, responsible-design section, final plan document | Architecture, quote verifier and FastAPI backend integration, landing page, GitHub and Vercel deployment, team coordination |
| **Lacsita K A** | Survey design, distribution and analysis (problem evidence) | User testing (collecting tester feedback), test set and evaluation, documentation |
| **V Jeevabharathi** | Baseline experiment: 24 chatbot runs, counting and analysis | Sarvam API integration and prompt testing, fallback-chain testing |
| **S Kaviya** | Target users and setting, review of experiment counts | Frontend testing and UI review (review screen, brief editor, copy and export) |

**How we worked:** the team built together on one laptop, taking turns at the keyboard. Significant parts of the code were drafted with an AI coding assistant (Claude) and then reviewed, tested, run and adapted by the team. Every member can walk through the full pipeline.

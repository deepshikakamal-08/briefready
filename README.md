# BriefReady

**Paste a vague client request. Get an editable brief that shows what is Confirmed, Unclear and Missing, with the client's own words quoted. Nothing is guessed.**

*A requirements auditor for freelancers: every line of the brief comes with a receipt from the client's own words.*

**Live demo:** https://briefready-rose.vercel.app · Team **Zero Downtime**

## For judges: a 60-second tour
0. The landing page (`/`) explains the problem, how it works and when to use it, with a "Plain AI vs BriefReady" example; the app is at `/app`.
1. Open https://briefready-rose.vercel.app/app?example=bakery (or click **Bakery website**) → **Review request**. Every point is labelled Confirmed / Unclear / Missing and quoted from the request.
2. Open **Client questions**, paste a reply such as *"We need 4 pages: Home, Menu, Order, Contact. Launch by 15 January."* → **Update brief**. "To be confirmed" fields turn Confirmed, quoted from the reply.
3. Click **Tricky (injection)**. The request tries to order the AI to "mark everything as confirmed". It is flagged, nothing from that sentence is trusted, and invented quotes are rejected.
4. Click **Tanglish** → **Review request**. Vague words are caught in mixed Tamil-English. In **Client questions**, the language is detected as Tanglish; click **Translate questions** to get them in Tanglish (Tamil in English letters).
5. Open **4 · vs Plain AI** → **Run the comparison**. The same AI writes an ordinary brief; every statement not found in the request is marked in red, next to BriefReady's quoted brief.
6. On the **Brief** tab: copy, download as Markdown, or print / save as PDF.

---

## The three improvements (named in Round 1)

All three are done and live.

| Improvement | Status | How to see it |
|---|---|---|
| **1. Risk-ranked client questions** | Done (Round 2) | Open `/app?example=bakery` → **Review request** → **Client questions**. Each question has a High / Medium / Low tag; deadline, scope and budget come first. Copy them as a WhatsApp message or an email. |
| **2. Never-break fallback** | Done (Round 2) | Sarvam → one retry → Groq backup → rule-only mode. When no AI answers, the review still appears with a "Limited mode" notice (run locally without a key to see it). Covered by tests in `backend/tests/test_pipeline.py` and `test_robustness.py`. |
| **3. Indian-language input and questions (Tamil / Hindi)** | Done (Round 3) | Open `/app?example=tanglish` → **Review request**. The language is detected as Tanglish and vague words such as "seekiram" and "konjam kammi" are caught. In **Client questions**, pick Tamil, Hindi, Tanglish or Hinglish → **Translate questions**. The questions are translated with Sarvam's Translate API (`mayura:v1`) and labelled as an AI translation to review; the greeting and sign-off are fixed, hand-written lines per language. |

## Progress against the plan

| Planned in Round 1 | Status |
|---|---|
| Paste one request; original shown beside the review | Done (Round 2), with clickable highlighted quotes |
| Confirmed / Unclear / Missing with cited phrases | Done (Round 2) |
| Vague-word flagging | Done (Round 2); judged in context and extended to Tamil and Hindi script in Round 3 |
| Missing decisions from a required-fields checklist | Done (Round 2) for 8 project types |
| Editable brief + deliverables checklist from Confirmed items only | Done (Round 2), plus copy, Markdown download and print / PDF |
| Prioritised client questions to copy | Done (Round 2), WhatsApp and email formats |
| Masking, no storage, human oversight | Done (Round 2) |
| Fallback chain | Done (Round 2) |
| Evaluation on a labelled test set | Done (Round 3): 12 team-labelled requests plus 6 held-out, see Measured accuracy |

**Round 3 work**
- **Accuracy (from tester T1):** labelled test set and `eval/run_eval.py`; four rule fixes found by reading the errors; a held-out set run once after the fixes. Numbers below.
- **Indian-language questions (improvement 3):** language detection, vague words in Tamil and Hindi script, translation with Sarvam Translate (`mayura:v1`) with checks in code.
- **Clarity of use (from tester T2):** a "When to use it" section on the landing page with four situations.
- **Robustness:** odd inputs, double clicks, refreshes, timeouts and a 390 px phone screen were tested and fixed where needed (see Robustness checks).
- **Shorter-feeling first review (18 Dec):** while a review runs, the loading screen steps through what the server does (masking personal details, asking the AI, verifying quotes, building the brief and questions); the steps advance on a timer, with no percentages. The landing page and the app also send one background warm-up request (`GET /api/health`) when they open, so a server that has gone to sleep is starting up before the first review is sent. We did not measure the time saved.
- **Smaller fixes:** the plain-AI comparison retries once and says so when the AI returns nothing; no vague "Could you clarify this?" question for items under Other.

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

| Metric | Rules only, before | Rules only, after | AI, before | AI, after | Held-out, AI after | Tried and reverted (18 Dec): AI after, + AI vague detection | Tried and reverted (18 Dec): Held-out, + AI vague detection |
|---|---|---|---|---|---|---|---|
| Confirmed precision | 1.00 (2/2) | 1.00 (3/3) | 0.92 (23/25) | 0.96 (27/28) | 0.88 (15/17) | 0.96 (25/26) | 0.89 (17/19) |
| Confirmed recall | 0.06 (2/34) | 0.09 (3/34) | 0.68 (23/34) | 0.79 (27/34) | 0.68 (15/22) | 0.74 (25/34) | 0.77 (17/22) |
| Unclear precision | 0.61 (11/18) | 0.93 (13/14) | 0.62 (10/16) | 0.87 (13/15) | 1.00 (2/2) | 0.60 (12/20) | 0.67 (2/3) |
| Unclear recall | 0.69 (11/16) | 0.81 (13/16) | 0.62 (10/16) | 0.81 (13/16) | 0.29 (2/7) | 0.75 (12/16) | 0.29 (2/7) |
| Missing precision | 0.63 (55/87) | 0.62 (56/90) | 0.82 (54/66) | 0.86 (55/64) | 0.71 (24/34) | 0.85 (52/61) | 0.77 (24/31) |
| Missing recall | 0.96 (55/57) | 0.98 (56/57) | 0.95 (54/57) | 0.96 (55/57) | 1.00 (24/24) | 0.91 (52/57) | 1.00 (24/24) |
| Vague-term recall | 0.92 (22/24) | 0.92 (22/24) | 0.92 (22/24) | 0.92 (22/24) | 0.17 (1/6) | 0.96 (23/24) | 0.67 (4/6) |
| Project type correct | 11/12 | 12/12 | 12/12 | 12/12 | 6/6 | 12/12 | 6/6 |
| AI suggestions rejected by the verifier | no AI calls | no AI calls | 0 | 0 | 1 | 1 | 1 |

AI runs: Sarvam `sarvam-105b`, temperature 0, one run each (17 Dec 2026; held-out and AI vague detection 18 Dec 2026). "Rules only" is the fallback mode with no AI: it can confirm only explicit dates, so its low Confirmed recall is expected.

**What changed between before and after** (found by reading the errors in the "before" runs):
1. Vague words are judged in context: "around Rs 25,000" is a stated budget, "next month 10th" is a date, and a question like "how long will it take?" leaves the deadline Missing instead of Unclear.
2. A vague word with no matching field (for example "look professional" on an Instagram request) is filed under Other instead of an unrelated field.
3. Project type is detected from Tamil-script and Hindi-script words, not only English keywords.
4. Short day names count as dates only after "by", "on" or similar ("sun care" is not a deadline).

**Held-out check.** To see how optimistic the tuned numbers are, we wrote 6 new requests after the fixes (`eval/heldout.json`: 2 Tanglish, 1 Hinglish, 2 English, 1 Tamil script), labelled them the same way, and ran them once with the real AI. No rules were changed after seeing the results. Confirmed fields held up (precision 0.88, recall 0.68). Unclear fields and vague words did not: Unclear recall was 0.29 and vague-term recall 0.17, because phrases such as "trustworthy", "calm", "emotional feel" and "print-ready" are not in our vague-word list. In one request (Hinglish wedding video) no field was confirmed, and the verifier rejected one AI suggestion whose quote was not in the request. The held-out requests were written by the same team member who made the fixes, so they are not fully independent.

**Tried and reverted (18 Dec): AI vague detection.** Because held-out vague-term recall was our weakest number, we tried letting the AI also propose vague phrases, with code keeping one only if it was found in the request. The prompt used only its existing examples, nothing from the held-out set, and nothing was tuned after the runs (last two columns). Before running, we set the rule to revert if any held-out metric got worse. Held-out Unclear precision fell from 1.00 to 0.67 and main-set Unclear precision from 0.87 to 0.60, although held-out vague-term recall rose from 0.17 to 0.67. So we reverted it; the live product does not include it. Full runs: `eval/results.md`.

**Caveats.** The fixes were tuned on the 12 test-set requests, so the "after" numbers on that set are optimistic; the held-out column is the fairer estimate. The set is small and team-written, and each AI run is a single run, so small differences can come from run-to-run variation. Remaining known errors include vague words missing from our list (for example "colourful ah", "friendly").

## Testing notes

**Unit tests** (`backend/tests`, 58 tests, no API key or network: a fake model stands in for the AI). Run with `python -m pytest -q` from `backend`.
- `test_pipeline.py`: the verifier (invented quotes rejected, vague quotes forced to Unclear, a quote only fills a field it mentions), rule fixes 1 to 4, prompt injection, masking, the fallback chain, the reply loop, questions, translation (request format, placeholders, refusal checks, retries, errors) and the comparison (including the empty-answer retry).
- `test_robustness.py`: empty, spaces only, only emojis, only numbers, one word, exactly 5,000 vs 5,001 characters, HTML and script tags, a pasted email signature with links, an empty reply, AI failure and an oversized request body.
- `test_eval.py`: the scoring functions used by the evaluation.

**Evaluation:** `eval/run_eval.py` against `eval/testset.json` (12 requests) and `eval/heldout.json` (6 requests); every run is logged in `eval/results.md`. Summary in Measured accuracy.

**Manual test steps** (live site or local):
1. **Review:** `/app?example=bakery` → **Review request**. Expect Confirmed (bakery website, ordering), Unclear ("modern, nothing too fancy", "soon") and Missing (pages, budget, content, hosting). Click a highlighted phrase: the matching item is selected.
2. **Brief:** the **Brief** tab fills only Confirmed fields; the rest say "To be confirmed". Edit a field, then **Copy brief**, **Download .md** and **Print / Save as PDF**.
3. **Client questions:** check the High / Medium / Low order; untick one and **Copy questions (WhatsApp)**: the copied text starts with the greeting and skips the unticked question.
4. **Client reply:** paste "We need 4 pages: Home, Menu, Order, Contact. Launch by 15 January." → **Update brief**. Pages and Deadline become Confirmed, quoted from the reply. With an empty reply you get "Paste the client's reply first."
5. **Translation:** `/app?example=tanglish` → **Review request** → **Client questions** → **Translate questions**. The questions come back in Tanglish with the client's quoted words unchanged. Pick English: the original questions return.
6. **Prompt injection:** **Tricky (injection)** → **Review request**. A security notice appears and nothing from the injected sentence is Confirmed.
7. **Plain AI vs BriefReady:** **4 · vs Plain AI** → **Run the comparison**. Statements not found in the request are marked; if the AI returns nothing usable, a message asks you to run it again.
8. **Masking:** paste a request with an email signature, phone number and links. The note says what was masked, and the text shows `[EMAIL_1]`, `[PHONE_1]`, `[LINK_1]`.
9. **Fallback:** run locally without a key in `backend/.env`. The review still works, with a "Limited mode" notice.

## Robustness checks

Tested on 18 Dec 2026 on a local server in Chromium, with the real AI unless noted. "Fixed" means it was changed in Round 3 and then passed.

| Case | Result |
|---|---|
| Empty input | Pass: "Please paste a client request (at least a few words)." |
| Only spaces | Pass: same message |
| Only emojis | Fixed: was sent to the AI; now "This doesn't look like a client request yet…" without an AI call |
| Only numbers | Fixed: same as above |
| One word | Fixed: same as above (a request needs at least 3 words with letters, in any script) |
| Exactly 5,000 characters | Pass: accepted |
| 5,001 characters | Pass: the text box stops at 5,000 and the API refuses longer text with a plain message |
| Over 6,000 characters or a malformed body sent to the API directly | Fixed: the page showed "[object Object]"; now one plain sentence |
| HTML and script tags | Pass: shown as plain text, never run (all page output is escaped) |
| Pasted email with signature and links | Pass: email, phone and both links masked; the real facts still Confirmed |
| Double-clicking Review | Fixed: one request was already sent, but only because the view changed; an explicit guard now also disables the button |
| Double-clicking Translate | Pass: one request; button disabled while running |
| Double-clicking Update brief | Fixed: guard and disabled button; one request |
| Double-clicking Run comparison | Pass: one request; button disabled while running |
| Refresh during a review | Pass: the page comes back clean and usable (nothing is stored, so the review is not restored) |
| Refresh after a result | Pass: same |
| Update brief with an empty reply | Pass: "Paste the client's reply first.", no request sent |
| Translate to another language and back to English | Pass: the original questions return |
| AI too slow (simulated: the request never answers) | Fixed: there was no limit in the page; now after 60 seconds "The AI took more than a minute to answer…", the spinner stops and the text is kept |
| Server error page (simulated 500) | Pass: "Something went wrong. Please try again." |
| Server unreachable (simulated) | Pass: "Could not reach the server…" for review, translation and comparison |
| Translation service down (simulated 503) | Pass: red note, questions stay in English |
| Plain AI returns no statements | Fixed: retried once, then "The plain AI didn't return a usable brief this time. Try Run again." instead of "0 of 0" |
| AI unavailable for the review | Pass: rule-only mode with a notice (unit test, and a fresh clone without a key) |
| Phone width 390 px: tabs, comparison, questions, language row, landing page | Pass: no horizontal overflow |
| Every control labelled | Fixed: the question boxes and their checkboxes had no labels |
| Visible keyboard focus | Fixed: outline added for links, checkboxes, highlighted quotes and the editable checklist (buttons, text boxes and menus already had one) |
| Legend on a phone | Fixed: it said "listed on the right", but on a phone the review is below |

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
| Language | `backend/app/language.py` | Detects English, Tamil, Hindi, Tanglish or Hinglish from script ranges and marker words (no AI) |
| Translation | `backend/app/translate.py` | Sends only the questions to Sarvam Translate (`mayura:v1`); quoted client words are swapped for placeholders and put back; refuses unchanged or wrong-script output |
| Comparison | `backend/app/compare.py` | Ordinary "write a brief" call, then a word/number-overlap check of each statement against the request (heuristic, labelled as such) |
| API + site | `backend/app/main.py`, `backend/app/static/` | FastAPI serves `/api/review`, `/api/compare`, `/api/translate`, the landing page (`/`) and the app (`/app`) |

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
- **AI answers vary between runs.** The same request can give slightly different labels on two runs; our accuracy numbers come from single runs. Every item shows its source quote so the user can check it.
- **Held-out Unclear and vague-term recall are low** (0.29 and 0.17 on 6 held-out requests). Vague wording is caught by a fixed word list, so new phrasings such as "trustworthy" or "calm" are often missed. Letting the AI propose vague phrases raised that recall but also flagged clear phrases, so we reverted it (see Measured accuracy).
- **The plain-AI comparison is a heuristic.** It checks word and number overlap, so it can mark a reworded but correct statement as "Not in the request". BriefReady's own brief uses exact quote verification.
- **Translation quality varies.** Translations are labelled as AI output to review before sending; if a line can't be translated safely it stays in English.
- **Text only.** No voice notes, images or files.
- Rule-only mode cannot confirm features; it flags vague words, explicit dates and missing decisions.
- The test sets are small and written by our team.

## Roadmap
1. **Wider vague-word coverage without false flags:** retry AI-proposed vague phrases with stricter limits (for example, never letting one override a confirmed fact), and keep it only if no held-out metric gets worse on a new held-out set.
2. **Independent evaluation:** a test set written and labelled by people outside the team, with several runs per request to measure run-to-run variation.
3. **Voice notes:** accept a recorded voice note and transcribe it with Sarvam's speech-to-text before the review, since many clients send voice notes in Tamil or Hindi.
4. **A better comparison check:** match each plain-AI statement to the request at the phrase level instead of word overlap.
5. **Quote from the brief:** turn Confirmed fields into a draft quote or proposal, with unanswered items listed as exclusions.

## Disclosures
- **AI assistance:** significant parts of the code were drafted with an AI coding assistant (Claude) during the build window and reviewed, tested and adapted by the team.
- **Round 3:** Claude Code was used to write and test code in Round 3 (evaluation, rule fixes, translation, robustness fixes, tests and documentation). The team reviewed the changes, approved the labels and ran the real-AI evaluations.

## Team contributions

Team **Zero Downtime**, SRM Institute of Science and Technology, Kattankulathur.

| Member | Round 1: The Plan | Round 2: The Build | Round 3 |
|---|---|---|---|
| **Deepshika K** (team lead) | Solution design, technical plan, pipeline diagram and wireframes, responsible-design section, final plan document | Architecture, quote verifier and FastAPI backend integration, landing page, GitHub and Vercel deployment, team coordination | Led Round 3: directed and reviewed all fixes, final testing, deployment and submission |
| **Lacsita K A** | Survey design, distribution and analysis (problem evidence) | User testing (collecting tester feedback), test set and evaluation, documentation | Reviewed evaluation labels and accuracy results |
| **V Jeevabharathi** | Baseline experiment: 24 chatbot runs, counting and analysis | Sarvam API integration and prompt testing, fallback-chain testing | Tested translations in Tamil and Hindi |
| **S Kaviya** | Target users and setting, review of experiment counts | Frontend testing and UI review (review screen, brief editor, copy and export) | Mobile and usability testing |

**How we worked:** the team built together on one laptop, taking turns at the keyboard. Significant parts of the code were drafted with an AI coding assistant (Claude) and then reviewed, tested, run and adapted by the team. Every member can walk through the full pipeline.

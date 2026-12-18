"""FastAPI app: serves the website and the /api/review endpoint."""
import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from .checklists import TYPES
from .compare import compare
from .language import LANGUAGES
from .translate import TranslateError, translate_lines
from .pipeline import MAX_CHARS, InputError, review

# Never log request bodies: they may contain client details.
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("briefready")

STATIC = Path(__file__).parent / "static"
app = FastAPI(title="BriefReady", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=STATIC), name="static")

BAD_INPUT = "The request was too long or not in the expected format. Please paste one request of at most 5000 characters."


@app.exception_handler(RequestValidationError)
async def friendly_validation_error(_request: Request, _exc: RequestValidationError):
    """Pydantic's default 422 body is a list of technical errors; the page needs one plain sentence."""
    return JSONResponse(status_code=422, content={"detail": BAD_INPUT})


class ReviewIn(BaseModel):
    text: str = Field(..., max_length=6000)
    project_type: str | None = None
    reply: str | None = Field(None, max_length=6000)


@app.get("/")
def landing():
    return FileResponse(STATIC / "landing.html")


@app.get("/app")
def tool():
    return FileResponse(STATIC / "index.html")


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/types")
def types():
    return [{"id": k, "label": v["label"]} for k, v in TYPES.items()]


@app.post("/api/review")
def api_review(body: ReviewIn):
    try:
        result = review(body.text, body.project_type or None, reply=body.reply)
    except InputError as e:
        raise HTTPException(status_code=400, detail=str(e))
    log.info("review mode=%s provider=%s type=%s confirmed=%d unclear=%d missing=%d rejected=%d",
             result["mode"], result["provider"], result["project_type"], *result["stats"].values())
    return result


class CompareIn(BaseModel):
    text: str = Field(..., max_length=6000)


@app.post("/api/compare")
def api_compare(body: CompareIn):
    if len(body.text.strip()) < 10 or len(body.text) > MAX_CHARS:
        raise HTTPException(status_code=400, detail="Please paste one request of 10 to 5000 characters.")
    result = compare(body.text)
    log.info("compare available=%s total=%s not_in_request=%s", result.get("available"), result.get("total"), result.get("not_in_request"))
    return result


class TranslateIn(BaseModel):
    lines: list[str] = Field(..., max_length=20)
    target: str


@app.get("/api/languages")
def languages():
    return [{"code": k, "label": v} for k, v in LANGUAGES.items()]


@app.post("/api/translate")
def api_translate(body: TranslateIn):
    if any(len(x) >= 600 for x in body.lines):
        raise HTTPException(status_code=400, detail="Each line must be under 600 characters.")
    try:
        result = translate_lines(body.lines, body.target)
    except TranslateError as e:
        raise HTTPException(status_code=e.status, detail=str(e))
    log.info("translate target=%s lines=%d provider=%s", body.target, len(body.lines), result.get("provider"))
    return result

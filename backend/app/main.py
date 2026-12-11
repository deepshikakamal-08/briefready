"""FastAPI app: serves the website and the /api/review endpoint."""
import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from .checklists import TYPES
from .compare import compare
from .pipeline import MAX_CHARS, InputError, review

# Never log request bodies: they may contain client details.
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("briefready")

STATIC = Path(__file__).parent / "static"
app = FastAPI(title="BriefReady", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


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

"""The web server: the API, and the built pages when they exist.

Notes and clues are never stored or logged. Errors are logged by type and endpoint only, and error
messages never repeat what was typed.
"""

import json
import logging
import os
import threading
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from starlette.exceptions import HTTPException

from slh import quota as quota_rules
from slh.adaption import Adaption, AIUnavailable
from slh.clues import Clue
from slh.engine import Engine
from slh.guesser import ask_for_guesses
from slh.quota import CounterDown, LimitReached, Quota
from slh.reader import MAX_CLUES, MAX_NOTES, MODELS, read_notes
from slh.settings import FOLDER

ROOT = Path(__file__).resolve().parent.parent
CONTENT = Path(__file__).resolve().parent / "content"
PAGES = ROOT / "web" / "dist"
RESULTS = ROOT / "eval" / "results" / "results.json"
MAX_BODY = 40_000  # bytes; 4,000 characters of any script fit easily
READ_SECONDS, GUESS_SECONDS = 35.0, 12.0  # together well under the 60 seconds that Vercel allows for a request
AI_GUESSES = 3
MAX_SENT = 2 * MAX_CLUES + 1  # clues read from notes, typed clues and one AI guess
MAX_TEXT = 120
log = logging.getLogger("slh")

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_TEXT)]
MESSAGES = {
    "invalid": "Something in this request is not in the right form. Check the clues and try again.",
    "too_long": f"The notes are too long. The limit is {MAX_NOTES:,} characters.",
    "daily_limit": "The AI reader has reached its limit for today. You can still type clues by hand.",
    "ai_unavailable": "The AI reader is not available right now. You can still type clues by hand.",
    "loading": "The place data is still loading. Try again in a few seconds.",
    "no_results": "The results have not been produced yet.",
    "not_found": "There is nothing at this address.",
    "server": "Something went wrong on our side. Nothing you typed was stored.",
}


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ClueIn(Strict):
    id: Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{1,20}$")]
    kind: Literal["name", "near", "travel", "region", "guess", "other"]
    names: Annotated[list[ShortText], Field(max_length=5)] = []
    hours: Annotated[float, Field(gt=0, le=200)] | None = None


class RankIn(Strict):
    clues: Annotated[list[ClueIn], Field(max_length=MAX_SENT)]
    scope: Literal["places", "stations"] = "places"
    asked: Annotated[list[Literal["town", "state", "train", "water", "district"]], Field(max_length=5)] = []


class NotesIn(Strict):
    notes: str


class Problem(Exception):
    def __init__(self, status: int, code: str):
        self.status, self.code = status, code


def answer_problem(status: int, code: str) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": MESSAGES[code]}}, status_code=status)


class Holder:
    """Loads the engine once, in the background. A request that needs it waits a while, then says "loading"."""

    def __init__(self, load=Engine.load, wait: float = 25.0):
        self._load, self._wait, self._lock = load, wait, threading.Lock()
        self._thread: threading.Thread | None = None
        self.engine: Engine | None = None

    def start(self) -> threading.Thread:
        with self._lock:
            if self._thread is None or (self.engine is None and not self._thread.is_alive()):
                self._thread = threading.Thread(target=self._run, daemon=True)
                self._thread.start()
            return self._thread

    def _run(self) -> None:
        try:
            self.engine = self._load()
        except Exception as error:
            log.error("could not load the engine: %s", type(error).__name__)

    def get(self) -> Engine:
        if self.engine is None:
            self.start().join(self._wait)
        if self.engine is None:
            raise Problem(503, "loading")
        return self.engine


def read_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def page_file(pages: Path, path: str) -> Path | None:
    """The built file at this address, if there is one. Other paths are refused before the disk is touched."""
    if not path or path.startswith("/") or any(mark in path for mark in ("\\", ":", "\0")):
        return None  # on Windows, "\\\\host\\share" would contact another computer
    wanted = (pages / path).resolve()
    return wanted if wanted.is_relative_to(pages.resolve()) and wanted.is_file() else None


def create_app(holder: Holder, client: Adaption, quota: Quota, pages: Path = PAGES, results: Path = RESULTS,
               ai_settings: Path = FOLDER / "ai.json") -> FastAPI:
    app = FastAPI(title="Sounds Like Home", docs_url=None, redoc_url=None, openapi_url=None)
    models = read_json(ai_settings) if ai_settings.exists() else {}
    outcome = read_json(results)["claim"]["outcome"] if results.exists() else None
    holder.start()

    @app.middleware("http")
    async def protect(request: Request, call_next) -> Response:
        size = request.headers.get("content-length", "0" if request.method in ("GET", "HEAD") else "unknown")
        if not size.isdigit() or int(size) > MAX_BODY:
            return answer_problem(413, "too_long")
        try:
            reply = await call_next(request)
        except Exception as error:  # the message could hold typed text, so only its type is logged
            log.error("%s at %s", type(error).__name__, request.url.path)
            return answer_problem(500, "server")
        reply.headers["Referrer-Policy"] = "no-referrer"
        reply.headers["X-Content-Type-Options"] = "nosniff"
        if request.url.path.startswith("/api/"):
            reply.headers["Cache-Control"] = "no-store"
        return reply

    @app.exception_handler(Problem)
    async def on_problem(_: Request, problem: Problem) -> JSONResponse:
        return answer_problem(problem.status, problem.code)

    @app.exception_handler(RequestValidationError)
    async def on_invalid(_: Request, __: RequestValidationError) -> JSONResponse:
        return answer_problem(422, "invalid")

    @app.exception_handler(HTTPException)
    async def on_http(_: Request, error: HTTPException) -> JSONResponse:
        return answer_problem(error.status_code, "not_found" if error.status_code == 404 else "invalid")

    @app.get("/api/health")
    def health() -> dict:
        return {"ready": holder.engine is not None, "ai": client.ready and quota.limit > 0,
                "max_notes": MAX_NOTES, "daily_limit": quota.limit}

    @app.get("/api/stations")
    def stations() -> dict:
        places = holder.get().places
        count = places.station_count
        return {"names": [places.display(place) for place in range(count)],
                "codes": [places.codes[place] for place in range(count)],
                "lat": [round(float(value), 4) for value in places.lat[:count]],
                "lon": [round(float(value), 4) for value in places.lon[:count]]}

    @app.get("/api/examples")
    def examples() -> list:
        return read_json(CONTENT / "examples.json")

    @app.get("/api/story")
    def story() -> dict:
        return read_json(CONTENT / "story.json")

    @app.get("/api/results")
    def show_results() -> dict:
        if not results.exists():
            raise Problem(404, "no_results")
        return read_json(results)

    @app.post("/api/rank")
    def rank(body: RankIn) -> dict:
        engine = holder.get()
        try:
            clues = [Clue(clue.id, clue.kind, tuple(clue.names), clue.hours) for clue in body.clues]
        except ValueError:
            raise Problem(422, "invalid") from None
        if len({clue.id for clue in clues}) != len(clues):
            raise Problem(422, "invalid")
        return engine.shortlist(clues, body.scope, set(body.asked))

    def use_ai() -> int:
        if not client.ready:
            raise Problem(503, "ai_unavailable")
        try:
            return quota.take()
        except LimitReached:
            raise Problem(429, "daily_limit") from None
        except CounterDown:
            raise Problem(503, "ai_unavailable") from None

    @app.post("/api/read-notes")
    def read(body: NotesIn) -> dict:
        if len(body.notes) > MAX_NOTES:
            raise Problem(413, "too_long")
        if not body.notes.strip():
            raise Problem(422, "invalid")
        left = use_ai()
        try:
            found = read_notes(client, models.get("reader", MODELS[0]), body.notes, READ_SECONDS)
        except AIUnavailable as error:
            log.warning("AI reader unavailable: %s", error.reason)
            raise Problem(503, "ai_unavailable") from None
        clues = [{"id": clue.id, "kind": clue.kind, "names": list(clue.names), "hours": clue.hours, "quote": clue.quote}
                 for clue in found.clues]
        # Only if the published comparison says that the AI on its own did as well or better.
        if outcome in ("level", "ai_ahead") and any(clue.kind != "other" for clue in found.clues):
            guess, left = guess_clue(found.clues, left)
            clues += [guess] if guess else []
        return {"clues": clues, "dropped": found.dropped, "left_today": left}

    def guess_clue(clues: list[Clue], left: int) -> tuple[dict | None, int]:
        """The AI model's own guesses as one clue, if it has any, and the calls left today."""
        try:
            left = quota.take()
            guesses = ask_for_guesses(client, models.get("reader", MODELS[0]), clues, timeout=GUESS_SECONDS)
        except (AIUnavailable, LimitReached, CounterDown):
            return None, left
        names = [", ".join(guess[key].replace(",", " ") for key in ("place", "district", "state"))[:MAX_TEXT]
                 for guess in guesses[:AI_GUESSES]]
        clue = {"id": "ai-guess", "kind": "guess", "names": names, "hours": None, "quote": ""}
        return (clue if names else None), left

    @app.get("/{path:path}")
    def page(path: str) -> Response:
        if path.startswith("api/"):
            raise Problem(404, "not_found")
        built = page_file(pages, path)
        if built:
            return FileResponse(built)
        if (pages / "index.html").exists():
            return FileResponse(pages / "index.html")  # the page's own router shows the right view
        return Response("The pages are not built yet. Run: npm --prefix web ci && npm --prefix web run build",
                        media_type="text/plain")

    return app


def make_app() -> FastAPI:
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "WARNING"))
    return create_app(Holder(), Adaption(tries=2), quota_rules.from_environment())

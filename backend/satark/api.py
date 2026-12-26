"""The HTTP API behind the website.

    uvicorn satark.api:app --port 8000

A deep check can take a minute with a local LLM, so POST returns an id straight away and the page
asks for progress. The quick result is ready within a second.
"""

import asyncio
import json
import logging
import secrets
import threading
import time
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from datetime import timedelta
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.types import Command
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import delete, func, select, update

from .agent import build_graph
from .checkpoints import open_checkpointer
from .config import settings
from .db import Check, Feedback, Passage, Session, Trace, create_tables, now
from .knowledge import load as load_knowledge
from .paths import REPORTS
from .prompts import active_versions
from .report import Loss, draft_complaint
from .text import redact, tidy
from .verdict import HEADLINE, LOW, SPAM

log = logging.getLogger(__name__)
workers = ThreadPoolExecutor(max_workers=4)
Situation = Literal["nothing", "clicked", "shared", "installed", "paid"]


def delete_old_checks(saver: BaseCheckpointSaver) -> None:
    """Remove checks past their keep date, with their traces, votes and saved graph states."""
    with Session.begin() as db:
        old = db.scalars(
            select(Check.id).where(Check.created < now() - timedelta(days=settings.keep_days))
        ).all()
        db.execute(delete(Check).where(Check.id.in_(old)))
    for check_id in old:
        saver.delete_thread(check_id)


async def _clean_daily(saver: BaseCheckpointSaver) -> None:
    while True:
        try:
            await asyncio.to_thread(delete_old_checks, saver)
        except Exception:
            log.exception("could not delete old checks, trying again tomorrow")
        await asyncio.sleep(24 * 60 * 60)


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    with Session() as db:
        empty = db.scalar(select(func.count()).select_from(Passage)) == 0
    if empty:
        load_knowledge()
    with Session.begin() as db:
        # A restart ends the checks that were running, so say so instead of waiting for ever.
        db.execute(update(Check).where(Check.status == "checking").values(status="failed"))
    with open_checkpointer() as saver:
        app.state.graph = build_graph(saver)
        cleaner = asyncio.create_task(_clean_daily(saver))
        yield
        cleaner.cancel()


app = FastAPI(title="Satark", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins.split(","),
                   allow_methods=["GET", "POST"], allow_headers=["*"])

_recent: dict[str, deque] = defaultdict(deque)
_lock = threading.Lock()


def rate_limit(request: Request) -> None:
    """At most N checks a minute from one address. Kept in memory, so it suits one server."""
    address, minute_ago = request.client.host, time.monotonic() - 60
    with _lock:
        times = _recent[address]
        while times and times[0] < minute_ago:
            times.popleft()
        if len(times) >= settings.checks_per_minute:
            raise HTTPException(429, "Too many checks. Please wait a minute and try again.")
        times.append(time.monotonic())


def admin(x_admin_token: Annotated[str, Header()] = "") -> None:
    if not settings.admin_token or not secrets.compare_digest(
        x_admin_token.encode(), settings.admin_token.encode()
    ):
        raise HTTPException(403, "The developer page needs the right token.")


class NewCheck(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    language: Literal["en", "hi"] = "en"

    @field_validator("message")
    @classmethod
    def has_words(cls, value: str) -> str:
        value = tidy(value)
        if sum(c.isalnum() for c in value) < 3:
            raise ValueError("Please paste the message you want to check.")
        return value


class Answer(BaseModel):
    situation: Situation


class Vote(BaseModel):
    correct: bool


def _public(state: dict) -> dict:
    """The part of the graph state that the page shows."""
    return {
        "risk": state["risk"],
        "headline": SPAM if state.get("kind") == "spam" else HEADLINE[state["risk"]],
        "kind": state.get("kind", ""),
        "signs": state["signs"], "links": state["links"],
        "quotes": (state.get("analysis") or {}).get("quotes", []) if state["risk"] != LOW else [],
        "explanation": state.get("explanation", ""), "similar": state.get("similar", []),
        "sources": state.get("sources", []), "situation": state["situation"],
        "steps": state.get("steps", []), "used_llm": state["used_llm"],
    }


def _save(check_id: str, **values) -> None:
    with Session.begin() as db:
        db.execute(update(Check).where(Check.id == check_id).values(**values))


def _run(graph, check_id: str, message: str, language: str) -> None:
    began = time.perf_counter()
    config = {"configurable": {"thread_id": check_id}, "recursion_limit": 25}
    first = {"check_id": check_id, "message": message, "language": language}
    try:
        for state in graph.stream(first, config, stream_mode="values"):
            if "risk" in state:  # the quick result shows while the agent is still working
                _save(check_id, result=_public(state))
        ms = round((time.perf_counter() - began) * 1000)
        _save(check_id, status="done", ms=ms)
    except Exception:
        log.exception("check %s failed", check_id)
        _save(check_id, status="failed")


def _find(check_id: str) -> Check:
    with Session() as db:
        check = db.get(Check, check_id)
    if check is None:
        raise HTTPException(404, "This check does not exist or has expired.")
    return check


def _view(check: Check) -> dict:
    return {"id": check.id, "status": check.status, "message": check.message,
            "language": check.language, "result": check.result or None}


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "llm": settings.llm}


@app.post("/checks", status_code=202, dependencies=[Depends(rate_limit)])
def start_check(new: NewCheck, request: Request) -> dict:
    # The original message goes no further than this line.
    check = Check(message=redact(new.message), language=new.language,
                  versions={"llm": settings.llm, "prompts": active_versions()})
    with Session.begin() as db:
        db.add(check)
    workers.submit(_run, request.app.state.graph, check.id, check.message, check.language)
    return {"id": check.id}


@app.get("/checks/{check_id}")
def read_check(check_id: str) -> dict:
    return _view(_find(check_id))


@app.post("/checks/{check_id}/answer")
def answer(check_id: str, given: Answer, request: Request) -> dict:
    """Resume the paused graph with what the person has already done."""
    check = _find(check_id)
    if check.status != "done":
        raise HTTPException(409, "The check has not finished yet.")
    graph = request.app.state.graph
    config = {"configurable": {"thread_id": check_id}}
    if check.result["risk"] == LOW:
        raise HTTPException(409, "This check needs no answer.")
    if graph.get_state(config).next:
        state = graph.invoke(Command(resume=given.situation), config)
    else:  # answered before: go back to the question and continue from there with the new answer
        paused = next(s for s in graph.get_state_history(config) if s.next == ("ask_user",))
        changed = graph.update_state(paused.config, given.model_dump(), as_node="ask_user")
        state = graph.invoke(None, changed)
    _save(check_id, result=_public(state))
    return _view(_find(check_id))


@app.post("/checks/{check_id}/feedback", status_code=204)
def feedback(check_id: str, vote: Vote) -> None:
    _find(check_id)
    with Session.begin() as db:
        db.merge(Feedback(check_id=check_id, correct=vote.correct))


@app.post("/checks/{check_id}/complaint")
def complaint(check_id: str, loss: Loss) -> dict:
    """Write a draft. It is returned to the person, never stored and never sent anywhere."""
    check = _find(check_id)
    if not check.result:
        raise HTTPException(409, "The check has not finished yet.")
    return {"draft": draft_complaint(check.message, check.result, loss)}


@app.get("/stats", dependencies=[Depends(admin)])
def stats() -> dict:
    with Session() as db:
        real = Check.status != "evaluation"
        checks = db.scalars(select(Check).where(real).order_by(Check.created.desc())
                            .limit(500)).all()
        votes = dict(db.execute(select(Feedback.correct, func.count())
                                .group_by(Feedback.correct)).all())
        steps = db.execute(
            select(Trace.step, func.count(), func.avg(Trace.ms), func.count(Trace.error),
                   func.sum(Trace.tokens_in + Trace.tokens_out))
            .join(Check, Check.id == Trace.check_id).where(real).group_by(Trace.step)
            .order_by(func.avg(Trace.ms).desc())).all()
        wrong = db.scalars(select(Check).join(Feedback, Feedback.check_id == Check.id)
                           .where(Feedback.correct.is_(False)).limit(20)).all()
    times = sorted(c.ms for c in checks if c.status == "done")
    evaluations = [json.loads(p.read_text(encoding="utf-8"))["summary"]
                   for p in sorted(REPORTS.glob("golden_test_*.json"))]
    return {
        "checks": len(checks), "failed": sum(c.status == "failed" for c in checks),
        "risks": {r: sum((c.result or {}).get("risk") == r for c in checks) for r in HEADLINE},
        "median_ms": times[len(times) // 2] if times else 0,
        "slow_ms": times[int(len(times) * 0.95)] if times else 0,
        "votes_right": votes.get(True, 0), "votes_wrong": votes.get(False, 0),
        "steps": [{"step": s, "runs": n, "average_ms": round(ms), "errors": e,
                   "tokens": int(t or 0)} for s, n, ms, e, t in steps],
        "marked_wrong": [{"id": c.id, "message": c.message, "risk": c.result.get("risk")}
                         for c in wrong],
        "evaluations": evaluations, "prompts": active_versions(), "llm": settings.llm,
    }

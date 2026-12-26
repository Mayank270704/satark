"""Recording what every step did, so a wrong answer can be explained later."""

import logging
import time
from contextlib import contextmanager

from .db import Session, Trace

log = logging.getLogger(__name__)


class Span:
    def __init__(self) -> None:
        self.output: dict = {}
        self.tokens_in = self.tokens_out = 0

    def add_usage(self, message) -> None:
        usage = getattr(message, "usage_metadata", None) or {}
        self.tokens_in += usage.get("input_tokens", 0)
        self.tokens_out += usage.get("output_tokens", 0)


@contextmanager
def trace(check_id: str, step: str):
    """Time a step and save it. If the step fails, the error is saved and raised again."""
    span, began, error = Span(), time.perf_counter(), None
    try:
        yield span
    except Exception as problem:
        error = f"{type(problem).__name__}: {problem}"[:500]
        raise
    finally:
        ms = round((time.perf_counter() - began) * 1000)
        try:
            with Session.begin() as db:
                db.add(Trace(check_id=check_id, step=step, ms=ms, tokens_in=span.tokens_in,
                             tokens_out=span.tokens_out, output=span.output, error=error))
        except Exception:  # losing a trace must not lose the user's answer
            log.exception("could not save the trace for %s", step)

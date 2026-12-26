"""Finding official advice, and scams other people reported. This is the retrieval part of RAG.

    python -m satark.knowledge      loads both into the database
"""

import logging
import re

import pandas as pd
import yaml
from sqlalchemy import delete, select

from .db import Passage, Session, create_tables, nearest
from .llm import embed
from .paths import DATA

log = logging.getLogger(__name__)
REPORTED = 1500
CLOSE = 0.60  # below this, a reported scam is not similar enough to mention


def load() -> None:
    create_tables()
    advice = yaml.safe_load((DATA / "advice.yaml").read_text(encoding="utf-8"))
    rows = [Passage(kind="advice", **{**a, "text": " ".join(a["text"].split())}) for a in advice]
    messages = pd.read_csv(DATA / "messages.csv")
    # Only the training part, so the test messages never help the agent.
    known = messages[(messages["source"] == "reported_india") & (messages["split"] == "train")]
    known = known[known["text"].str.len() >= 40]  # "Hi" and the like match everything
    known = known.drop_duplicates("group").head(REPORTED)
    rows += [Passage(id=f"scam-{i}", kind="scam", text=t) for i, t in known["text"].items()]

    vectors = None
    try:
        for start in range(0, len(rows), 64):
            batch = rows[start:start + 64]
            vectors = embed([f"{r.title}. {r.text}" if r.title else r.text for r in batch])
            for row, vector in zip(batch, vectors or [None] * len(batch), strict=True):
                row.embedding = vector
    except Exception as problem:  # the site still works with word search
        log.warning("The embedding model is not available (%s). Start Ollama, then run "
                    "`python -m satark.knowledge` to add search by meaning.", problem)
        vectors = None
        for row in rows:
            row.embedding = None
    with Session.begin() as db:
        db.execute(delete(Passage))
        db.add_all(rows)
    print(f"Loaded {len(rows)} passages, {'with' if vectors else 'without'} embeddings")


def _words(text: str) -> set[str]:
    return set(re.findall(r"[^\W\d_]{3,}", text.lower()))


def search_advice(query: str, limit: int = 3) -> list[dict]:
    """Search by meaning when embeddings are on, and by shared words when they are off or down."""
    try:
        vectors = embed([query])
    except Exception:
        log.warning("embedding model unavailable, using word search", exc_info=True)
        vectors = None
    hits = [p for p, _ in nearest(vectors[0], "advice", limit)] if vectors else []
    if not hits:
        with Session() as db:
            advice = db.scalars(select(Passage).where(Passage.kind == "advice")).all()
        wanted = _words(query)
        ranked = sorted(advice, key=lambda p: -len(wanted & _words(f"{p.title} {p.text}")))
        hits = ranked[:limit]
    return [{"id": p.id, "title": p.title, "text": p.text, "source": p.source, "url": p.url}
            for p in hits]


def similar_reports(message: str, limit: int = 2) -> list[dict]:
    try:
        vectors = embed([message])
    except Exception:
        log.warning("embedding model unavailable, skipping similar reports", exc_info=True)
        return []
    if not vectors:
        return []
    return [{"text": p.text, "similarity": round(s, 2)}
            for p, s in nearest(vectors[0], "scam", limit) if s >= CLOSE]


if __name__ == "__main__":
    load()

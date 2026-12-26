"""Tables, and vector search over advice and reported scams."""

import uuid
from datetime import UTC, datetime

import numpy as np
from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    JSON,
    DateTime,
    ForeignKey,
    String,
    Text,
    create_engine,
    event,
    select,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from .config import settings

SIZE = 768  # length of the vectors made by paraphrase-multilingual
Embedding = Vector(SIZE).with_variant(JSON(), "sqlite")


def now() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    pass


class Check(Base):
    __tablename__ = "checks"
    id: Mapped[str] = mapped_column(String(32), primary_key=True,
                                    default=lambda: uuid.uuid4().hex)
    created: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)
    status: Mapped[str] = mapped_column(String(20), default="checking")
    message: Mapped[str] = mapped_column(Text)  # already redacted, the original is never stored
    language: Mapped[str] = mapped_column(String(10), default="en")
    result: Mapped[dict] = mapped_column(JSON, default=dict)
    versions: Mapped[dict] = mapped_column(JSON, default=dict)
    ms: Mapped[int] = mapped_column(default=0)


class Trace(Base):
    """One step of one check: which part ran, for how long, with what result."""

    __tablename__ = "traces"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    check_id: Mapped[str] = mapped_column(ForeignKey("checks.id", ondelete="CASCADE"), index=True)
    created: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    step: Mapped[str] = mapped_column(String(40))
    ms: Mapped[int]
    tokens_in: Mapped[int] = mapped_column(default=0)
    tokens_out: Mapped[int] = mapped_column(default=0)
    output: Mapped[dict] = mapped_column(JSON, default=dict)
    error: Mapped[str | None] = mapped_column(Text)


class Feedback(Base):
    __tablename__ = "feedback"
    check_id: Mapped[str] = mapped_column(ForeignKey("checks.id", ondelete="CASCADE"),
                                          primary_key=True)
    created: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    correct: Mapped[bool]


class Passage(Base):
    """Something the agent can look up: a piece of advice, or a scam that people reported."""

    __tablename__ = "passages"
    id: Mapped[str] = mapped_column(String(60), primary_key=True)
    kind: Mapped[str] = mapped_column(String(10), index=True)  # "advice" or "scam"
    title: Mapped[str] = mapped_column(Text, default="")
    text: Mapped[str] = mapped_column(Text)
    source: Mapped[str] = mapped_column(Text, default="")
    url: Mapped[str] = mapped_column(Text, default="")
    embedding: Mapped[list | None] = mapped_column(Embedding)


engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
)
if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def _enforce_foreign_keys(connection, _record) -> None:
        connection.execute("PRAGMA foreign_keys=ON")


Session = sessionmaker(engine, expire_on_commit=False)


def create_tables() -> None:
    if engine.dialect.name == "postgresql":
        with engine.begin() as connection:
            connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(engine)


def nearest(vector: list[float], kind: str, limit: int) -> list[tuple[Passage, float]]:
    """The passages closest in meaning, each with a similarity from -1 to 1."""
    with Session() as db:
        query = select(Passage).where(Passage.kind == kind, Passage.embedding.is_not(None))
        if engine.dialect.name == "postgresql":  # pgvector compares inside the database
            distance = Passage.embedding.cosine_distance(vector).label("distance")
            rows = db.execute(query.add_columns(distance).order_by(distance).limit(limit)).all()
            return [(passage, 1 - float(d)) for passage, d in rows]
        passages = db.scalars(query).all()  # SQLite has no vector type, so compare in Python
        if not passages:
            return []
        matrix, wanted = np.array([p.embedding for p in passages]), np.array(vector)
        scores = matrix @ wanted / (np.linalg.norm(matrix, axis=1) * np.linalg.norm(wanted))
        return [(passages[i], float(scores[i])) for i in np.argsort(-scores)[:limit]]

from typing import Literal

from langgraph.graph import MessagesState
from pydantic import BaseModel, Field

Kind = Literal[
    "bank_or_kyc", "electricity", "job", "police_or_customs", "upi_or_refund",
    "investment", "lottery", "loan", "family_emergency", "app_install", "delivery", "sim",
    "other_scam",
]


class Analysis(BaseModel):
    """What the message is trying to do.

    The order matters. A small model answers field by field, and it judges much better after it has
    written its reason down.
    """

    explanation: str = Field(
        min_length=20, description="Two short sentences for an ordinary person")
    is_scam: bool = Field(description="True for a trick, false for a normal message")
    kind: Kind = Field(description="The closest kind of scam, or other_scam")
    quotes: list[str] = Field(
        description="Up to 3 short suspicious phrases copied exactly from the message, or an empty "
                    "list")


class CheckState(MessagesState):
    check_id: str
    message: str  # redacted before it gets here
    language: str
    scam_probability: float
    probabilities: dict[str, float]
    signs: list[dict]
    links: list[dict]
    rounds: int
    findings: list[str]
    analysis: dict | None
    risk: str
    kind: str
    explanation: str
    similar: list[dict]
    sources: list[dict]
    situation: str
    steps: list[str]
    used_llm: bool

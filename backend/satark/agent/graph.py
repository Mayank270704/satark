"""The check as a LangGraph state machine.

quick_check -> investigate <-> tools -> analyse -> decide -> ask_user -> advise
     |                                               ^
     +------- clearly fine, or the LLM is off -------+

ask_user pauses the graph. The check waits there, saved by the checkpointer, until the person says
what they have already done.
"""

import logging

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import interrupt
from sqlalchemy import select

from ..advice import SITUATIONS, SOURCES, steps_for
from ..classifier import probabilities
from ..db import Passage, Session
from ..knowledge import similar_reports
from ..links import check_link
from ..llm import chat_model
from ..prompts import load_prompt
from ..signals import as_dicts, find_signs
from ..text import find_links
from ..tracing import trace
from ..verdict import CAUTION, LIKELY, LOW, decide, is_spam
from .state import Analysis, CheckState
from .tools import TOOLS

log = logging.getLogger(__name__)
MAX_ROUNDS = 3

SIGN_KIND = {
    "remote_app": "app_install", "fake_authority": "police_or_customs", "prize": "lottery",
    "sure_profit": "investment", "easy_job": "job", "receive_with_pin": "upi_or_refund",
    "money_from_family": "family_emergency", "send_back": "upi_or_refund",
    "asks_for_code": "bank_or_kyc", "kyc_update": "bank_or_kyc",
}


def quick_check(state: CheckState) -> dict:
    """The instant part: trained model, fixed rules and link checks. No LLM."""
    message = state["message"]
    with trace(state["check_id"], "quick_check") as span:
        p = probabilities(message)
        signs = as_dicts(find_signs(message))
        links = [check_link(link) for link in find_links(message)[:5]]
        risk = decide(message, p["scam"], signs, links)
        span.output = {"probabilities": p, "signs": [s["name"] for s in signs], "risk": risk}
    return {"scam_probability": p["scam"], "probabilities": p, "signs": signs, "links": links,
            "risk": risk, "rounds": 0, "analysis": None, "used_llm": False, "situation": "nothing"}


def investigate(state: CheckState) -> dict:
    """The LLM decides what to look up."""
    if state["rounds"] >= MAX_ROUNDS:  # enough looking up, so go on with what was found
        return {"rounds": MAX_ROUNDS + 1}
    history = state.get("messages", [])
    new = []
    if not history:
        prompt = load_prompt("investigate")
        links = ", ".join(link["link"] for link in state["links"]) or "none"
        new = [SystemMessage(prompt["system"]),
               HumanMessage(prompt["user"].format(message=state["message"], links=links))]
    try:
        with trace(state["check_id"], "investigate") as span:
            reply = chat_model().bind_tools(TOOLS).invoke([*history, *new])
            span.add_usage(reply)
            span.output = {"tools": [{"name": c["name"], "args": c["args"]}
                                     for c in reply.tool_calls]}
    except Exception:
        log.exception("the LLM failed, so the check goes on without it")
        return {"rounds": MAX_ROUNDS + 1}
    return {"messages": [*new, reply], "rounds": state["rounds"] + 1}


def analyse(state: CheckState) -> dict:
    """Turn what was found into typed fields, and drop quotes the LLM made up."""
    findings = [f"- Warning sign: {s['why']} (\"{s['quote']}\")" for s in state["signs"]]
    findings += [f"- Link {li['link']}: {' '.join(li['reasons'])}" for li in state["links"]]
    findings += [m.content for m in state.get("messages", []) if m.type == "tool"]
    prompt = load_prompt("analyse")
    ask = prompt["user"].format(message=state["message"], findings="\n".join(findings) or "none")
    try:
        with trace(state["check_id"], "analyse") as span:
            model = chat_model().with_structured_output(Analysis, include_raw=True)
            answer = model.invoke([SystemMessage(prompt["system"]), HumanMessage(ask)])
            span.add_usage(answer["raw"])
            if answer["parsed"] is None:
                raise ValueError(f"unreadable answer: {answer['parsing_error']}")
            found = answer["parsed"]
            text = " ".join(state["message"].lower().split())
            # A quote must be in the message, and must be a part of it rather than all of it.
            real = [q for q in found.quotes[:3]
                    if 3 < len(q.strip()) <= max(60, len(text) / 2)
                    and " ".join(q.lower().split()) in text]
            span.output = {"is_scam": found.is_scam, "kind": found.kind,
                           "quotes": len(found.quotes), "real": len(real)}
    except Exception:
        log.exception("the LLM failed, so the check goes on without it")
        return {}
    return {"analysis": found.model_dump() | {"quotes": real}, "used_llm": True}


def _kind(state: CheckState, analysis: dict | None) -> str:
    """Rules name the kind when they can. A small LLM is better at explaining than at sorting."""
    text = state["message"].lower()
    if any(w in text for w in ("electricity", "bijli", "बिजली")):
        return "electricity"
    named = [SIGN_KIND[s["name"]] for s in state["signs"] if s["name"] in SIGN_KIND]
    if named:
        return named[0]
    return analysis["kind"] if analysis and analysis["is_scam"] else "other_scam"


def decide_risk(state: CheckState) -> dict:
    """Code has the last word. The LLM may raise the risk to caution, but can never lower it."""
    analysis, risk = state["analysis"], state["risk"]
    with trace(state["check_id"], "decide") as span:
        sees_scam = bool(analysis and analysis["is_scam"] and analysis["quotes"])
        if risk == LOW and sees_scam and state["scam_probability"] >= LIKELY:
            risk = CAUTION
        spam = is_spam(state["message"], risk, state["probabilities"])
        kind = _kind(state, analysis) if risk != LOW else "spam" if spam else "not_a_scam"
        # Shown only when the LLM and the verdict agree. "No clear signs" needs no LLM text.
        agrees = analysis and analysis["is_scam"] and risk != LOW
        explanation = analysis["explanation"] if agrees else ""
        ids = [] if risk == LOW else SOURCES[kind]
        with Session() as db:
            rows = {p.id: p for p in db.scalars(select(Passage).where(Passage.id.in_(ids)))}
        sources = [{"title": rows[i].title, "text": rows[i].text, "source": rows[i].source,
                    "url": rows[i].url} for i in ids if i in rows]
        similar = [] if risk == LOW else similar_reports(state["message"], 1)
        span.output = {"risk": risk, "kind": kind, "raised": risk != state["risk"]}
    return {"risk": risk, "kind": kind, "explanation": explanation, "sources": sources,
            "similar": similar, "steps": steps_for("nothing", risk, state["language"], spam)}


def ask_user(state: CheckState) -> dict:
    situation = interrupt({"question": "What have you done so far?", "options": SITUATIONS})
    return {"situation": situation if situation in SITUATIONS else "nothing"}


def advise(state: CheckState) -> dict:
    with trace(state["check_id"], "advise") as span:
        span.output = {"situation": state["situation"]}
        return {"steps": steps_for(state["situation"], state["risk"], state["language"])}


def after_quick_check(state: CheckState) -> str:
    # Most messages are harmless. Skipping the LLM for them saves time and money.
    unclear = any(link["risk"] != "low" for link in state["links"])
    clearly_fine = state["scam_probability"] < LIKELY and not state["signs"] and not unclear
    return "decide" if chat_model() is None or clearly_fine else "investigate"


def after_investigate(state: CheckState) -> str:
    if state["rounds"] > MAX_ROUNDS:
        return "analyse" if state.get("messages") else "decide"
    return "tools" if state["messages"][-1].tool_calls else "analyse"


def after_decide(state: CheckState) -> str:
    return END if state["risk"] == LOW else "ask_user"


def build_graph(checkpointer: BaseCheckpointSaver):
    g = StateGraph(CheckState)
    g.add_node("quick_check", quick_check)
    g.add_node("investigate", investigate)
    g.add_node("tools", ToolNode(TOOLS))
    g.add_node("analyse", analyse)
    g.add_node("decide", decide_risk)
    g.add_node("ask_user", ask_user)
    g.add_node("advise", advise)
    g.add_edge(START, "quick_check")
    g.add_conditional_edges("quick_check", after_quick_check, ["investigate", "decide"])
    g.add_conditional_edges("investigate", after_investigate, ["tools", "analyse", "decide"])
    g.add_edge("tools", "investigate")
    g.add_edge("analyse", "decide")
    g.add_conditional_edges("decide", after_decide, ["ask_user", END])
    g.add_edge("ask_user", "advise")
    g.add_edge("advise", END)
    return g.compile(checkpointer=checkpointer)

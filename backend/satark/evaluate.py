"""Run the golden messages through the whole system and score the answers.

    python -m satark.evaluate                    test messages, current settings
    python -m satark.evaluate --split dev
    python -m satark.evaluate --gate             fail if scores drop below data/eval/gate.yaml

A scam counts as caught when Satark says "high" or "caution". A safe message counts as right only
when Satark says "low", and spam only when Satark names it as spam.
"""

import argparse
import json
import re
import sys
import time

import yaml
from langgraph.checkpoint.memory import InMemorySaver

from .agent import build_graph
from .classifier import probabilities
from .config import settings
from .db import Check, Session, create_tables
from .paths import DATA, REPORTS
from .prompts import active_versions
from .text import redact, tidy
from .verdict import LIKELY, LOW


def run(split: str) -> list[dict]:
    graph, rows = build_graph(InMemorySaver()), []
    lines = (DATA / "eval" / "golden.jsonl").read_text(encoding="utf-8").splitlines()
    for case in map(json.loads, lines):
        if case["split"] != split:
            continue
        message = redact(tidy(case["text"]))
        with Session.begin() as db:
            check = Check(message=message, status="evaluation")
            db.add(check)
        began = time.perf_counter()
        config = {"configurable": {"thread_id": check.id}, "recursion_limit": 25}
        out = graph.invoke({"check_id": check.id, "message": message, "language": "en"}, config)
        rows.append({
            "id": case["id"], "expected": case["expected"], "topic": case["kind"],
            "risk": out["risk"], "kind": out["kind"], "used_llm": out["used_llm"],
            "right": out["kind"] == "spam" if case["expected"] == "spam"
                else (out["risk"] != LOW) == (case["expected"] == "scam"),
            "model_alone_right":
                (probabilities(message)["scam"] >= LIKELY) == (case["expected"] == "scam"),
            "seconds": round(time.perf_counter() - began, 1), "explanation": out["explanation"],
        })
        print(f"{'ok  ' if rows[-1]['right'] else 'MISS'} {case['id']} {case['expected']:5}"
              f"{out['risk']:8} {out['kind']:18} {rows[-1]['seconds']:5}s", flush=True)
    return rows


def summarise(rows: list[dict]) -> dict:
    scams = [r for r in rows if r["expected"] == "scam"]
    safe = [r for r in rows if r["expected"] == "safe"]
    spam = [r for r in rows if r["expected"] == "spam"]
    ordinary = [r | {"not_spam": r["kind"] != "spam"} for r in safe if r["topic"] != "promo"]
    times = sorted(r["seconds"] for r in rows)

    def count(group: list[dict], key: str) -> str:
        return f"{sum(r[key] for r in group)}/{len(group)}"

    return {
        "llm": settings.llm, "prompts": active_versions(),
        "scams_caught": count(scams, "right"), "safe_kept_safe": count(safe, "right"),
        "spam_named": count(spam, "right"), "ordinary_not_called_spam": count(ordinary, "not_spam"),
        "model_alone_scams_caught": count(scams, "model_alone_right"),
        "model_alone_safe_kept_safe": count(safe, "model_alone_right"),
        "llm_used_on": count(rows, "used_llm"),
        "median_seconds": times[len(times) // 2], "slowest_seconds": times[-1],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test"], default="test")
    parser.add_argument("--gate", action="store_true")
    args = parser.parse_args()
    create_tables()
    rows = run(args.split)
    summary = summarise(rows)
    print(json.dumps(summary, indent=2))
    REPORTS.mkdir(exist_ok=True)
    name = re.sub(r"[^a-z0-9.]+", "-", settings.llm.lower())
    out = {"summary": summary, "cases": rows}
    (REPORTS / f"golden_{args.split}_{name}.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.gate:
        gate = yaml.safe_load((DATA / "eval" / "gate.yaml").read_text())
        failed = []
        for key, least in gate.items():
            right, total = map(int, summary[key].split("/"))
            if right / total < least:
                failed.append(f"{key} is {right}/{total}, the minimum is {least:.0%}")
        if failed:
            sys.exit("Release blocked: " + "; ".join(failed))
        print("Release gate passed")


if __name__ == "__main__":
    main()

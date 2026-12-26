import time
from datetime import timedelta

import pytest
from sqlalchemy import select

from satark import api
from satark.api import app
from satark.config import settings
from satark.db import Check, Session, Trace, now

SCAM = ("Dear SBI user, your YONO account will be blocked today. Update PAN: "
        "http://sbi-kyc.xyz/pan or call 9876543210")


def finish(client, message, language="en"):
    response = client.post("/checks", json={"message": message, "language": language})
    assert response.status_code == 202, response.text
    for _ in range(200):
        check = client.get(f"/checks/{response.json()['id']}").json()
        if check["status"] != "checking":
            return check
        time.sleep(0.05)
    raise AssertionError("the check did not finish")


def test_whole_visit(client):
    check = finish(client, SCAM)
    path = f"/checks/{check['id']}"
    assert check["status"] == "done"
    assert check["result"]["risk"] == "high"
    assert check["result"]["sources"]
    assert "9876543210" not in str(check)

    paid = client.post(f"{path}/answer", json={"situation": "paid"}).json()["result"]
    clicked = client.post(f"{path}/answer", json={"situation": "clicked"}).json()["result"]
    assert paid["situation"] == "paid"
    assert clicked["situation"] == "clicked"  # the answer can be changed
    assert paid["steps"] != clicked["steps"]

    draft = client.post(f"{path}/complaint", json={"amount": "Rs 4,000"}).json()["draft"]
    assert "Rs 4,000" in draft
    assert "sbi-kyc.xyz" in draft
    assert client.post(f"{path}/feedback", json={"correct": False}).status_code == 204


def test_safe_message(client):
    check = finish(client, "Happy birthday! See you at the party tonight.")
    assert check["result"]["risk"] == "low"
    answer = client.post(f"/checks/{check['id']}/answer", json={"situation": "paid"})
    assert answer.status_code == 409


def test_spam_is_named(client):
    check = finish(client, "Hey! Book bus tickets with the Student Special Offer and save up to "
                           "Rs. 400! Use Code: STUDENT and book now! u3.mnge.co/ckF17ua")
    assert check["result"]["risk"] == "low"
    assert check["result"]["headline"] == "This looks like spam"
    assert "own app" in " ".join(check["result"]["steps"])


def test_hinglish_steps(client):
    assert finish(client, SCAM, "hi")["result"]["steps"] != finish(client, SCAM)["result"]["steps"]


@pytest.mark.parametrize("message", ["", "  ", "??", "x" * 4001])
def test_bad_messages_are_refused(client, message):
    assert client.post("/checks", json={"message": message}).status_code == 422


def test_unknown_check(client):
    assert client.get("/checks/nope").status_code == 404


def test_stats_need_the_token(client):
    assert client.get("/stats").status_code == 403
    assert client.get("/stats", headers={"X-Admin-Token": "wrong"}).status_code == 403
    stats = client.get("/stats", headers={"X-Admin-Token": "test-token"}).json()
    assert stats["checks"] >= 1
    assert {s["step"] for s in stats["steps"]} >= {"quick_check", "decide"}


def test_rate_limit(client, monkeypatch):
    monkeypatch.setattr(settings, "checks_per_minute", 2)
    api._recent.clear()
    codes = [client.post("/checks", json={"message": "hello there"}).status_code for _ in range(3)]
    assert codes == [202, 202, 429]
    api._recent.clear()


def test_old_checks_are_fully_deleted(client):
    check = finish(client, SCAM)
    saver = app.state.graph.checkpointer
    config = {"configurable": {"thread_id": check["id"]}}
    assert saver.get(config)
    with Session.begin() as db:
        db.get(Check, check["id"]).created = now() - timedelta(days=settings.keep_days + 1)
    api.delete_old_checks(saver)
    assert client.get(f"/checks/{check['id']}").status_code == 404
    assert saver.get(config) is None
    with Session() as db:
        assert not db.scalars(select(Trace).where(Trace.check_id == check["id"])).all()

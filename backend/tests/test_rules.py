import pytest

from satark.links import check_link
from satark.signals import find_signs
from satark.verdict import CAUTION, HIGH, LOW, decide, is_spam


@pytest.mark.parametrize(("link", "risk"), [
    ("https://www.sbi.co.in/login", "low"),
    ("https://netbanking.hdfc.bank.in", "low"),
    ("http://sbi-kyc.xyz/pan", "high"),
    ("http://amaz0n-offers.com", "high"),
    ("http://sbi.co.in.login-help.top", "high"),
    ("http://sbi.co.in@evil.com/x", "high"),
    ("http://192.168.4.4/pay", "high"),
    ("https://files.example.com/support.apk", "high"),
    ("https://bit.ly/3abc", "unknown"),
    ("https://t.me/riya_hr", "unknown"),
])
def test_links(link, risk):
    assert check_link(link)["risk"] == risk


@pytest.mark.parametrize(("text", "sign"), [
    ("Please share your OTP with our officer", "asks_for_code"),
    ("Do not wait, share your OTP", "asks_for_code"),
    ("apna OTP jaldi bhejo", "asks_for_code"),
    ("Install AnyDesk for refund", "remote_app"),
    ("You are under digital arrest", "fake_authority"),
    ("Pay registration fee Rs 500", "pay_first"),
])
def test_signs_quote_the_message(text, sign):
    found = {s.name: s for s in find_signs(text)}
    assert sign in found
    assert found[sign].quote in text


@pytest.mark.parametrize("text", [
    "Never share your OTP with anyone", "Do not share OTP or PIN with bank staff",
])
def test_good_advice_is_not_a_sign(text):
    assert "asks_for_code" not in {s.name for s in find_signs(text)}


def test_verdict():
    bad = [{"risk": "high"}]
    strong, weak = [{"strong": True}], [{"strong": False}]
    assert decide("hello", 0.01, [], bad) == HIGH
    assert decide("hello", 0.9, strong, []) == HIGH
    assert decide("hello", 0.1, strong, []) == CAUTION
    assert decide("hello", 0.9, weak, []) == CAUTION
    assert decide("hello", 0.9, [], []) == LOW  # it asks for nothing


def test_spam_never_hides_a_risk():
    promo = {"promo": 0.9, "safe": 0.05, "scam": 0.05}
    safe = {"promo": 0.1, "safe": 0.8, "scam": 0.1}
    assert is_spam("hello", LOW, promo)
    assert is_spam("Kapdon par 40% tak ki chhoot", LOW, safe)
    assert not is_spam("Kal milte hain", LOW, safe)
    assert not is_spam("Flat 50% off", HIGH, promo)
    assert not is_spam("Flat 50% off", CAUTION, promo)

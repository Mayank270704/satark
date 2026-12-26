"""The final risk level. Plain code decides, so a clever message cannot talk an LLM out of it."""

import re

HIGH, CAUTION, LOW = "high", "caution", "low"
LIKELY = 0.50  # the model thinks "scam" is more likely than everything else together
VERY_LIKELY = 0.85

HEADLINE = {
    HIGH: "This looks like a scam",
    CAUTION: "Be careful with this message",
    LOW: "No clear signs of a scam",
}
SPAM = "This looks like spam"


# Words of an offer. They only separate spam from ordinary messages and never lower the risk.
OFFER = re.compile(
    r"\b\d{1,3} ?% (?:tak )?(?:ki )?(?:off|discount|chhoot|cashback|scholarship)\b|"
    r"\b(?:flat|upto|up to)\b[^.\n]{0,15}\b(?:off|discount|cashback)\b|"
    r"\b(?:buy ?\d,? (?:and |& )?get ?\d|coupon|promo code|use code|chhoot|admissions? open|"
    r"enroll? (?:now|today)|shop now|order now|book now|limited (?:period|seats)|t ?& ?c apply|"
    r"welcome bonus|free demo)\b|छूट", re.IGNORECASE)


def is_spam(text: str, risk: str, probabilities: dict[str, float]) -> bool:
    """Unwanted advertising: no trick was found, but it is not an ordinary message either."""
    promo = max(probabilities, key=probabilities.get) == "promo"
    return risk == LOW and (promo or bool(OFFER.search(text)))


def wants_action(text: str, links: list[dict]) -> bool:
    """Does the message ask the reader to click, call or reply to someone unverified?"""
    if any(link["risk"] != "low" for link in links):
        return True
    asks = r"\b(?:call|contact|whatsapp|click|reply|phone|dial|sampark|message)\b"
    return bool(re.search(asks, text, re.IGNORECASE)) and "[phone]" in text


def decide(text: str, scam_probability: float, signs: list[dict], links: list[dict]) -> str:
    strong = any(s["strong"] for s in signs)
    bad_link = any(link["risk"] == "high" for link in links)
    asks = wants_action(text, links)
    likely = scam_probability >= LIKELY

    if bad_link or (strong and (likely or asks)):
        return HIGH
    if likely and asks and (signs or scam_probability >= VERY_LIKELY):
        return HIGH
    if strong or (likely and (asks or signs)) or (asks and signs):
        return CAUTION
    return LOW

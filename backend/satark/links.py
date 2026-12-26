"""Judging a link from its address alone. Links are never opened, so checking one is safe."""

import re
from difflib import SequenceMatcher
from urllib.parse import urlsplit

import tldextract

# suffix_list_urls=() uses the list shipped with the package, so no network call is made.
_extract = tldextract.TLDExtract(suffix_list_urls=())

# Only registered organisations can get these endings.
RESERVED = (".bank.in", ".gov.in", ".nic.in")

OFFICIAL = {
    "sbi": {"sbi.co.in", "onlinesbi.sbi", "onlinesbi.com", "sbicard.com", "sbiyono.sbi"},
    "yono": {"sbi.co.in", "onlinesbi.sbi", "sbiyono.sbi"},
    "hdfc": {"hdfcbank.com", "hdfc.com", "hdfclife.com", "hdfcergo.com"},
    "icici": {"icicibank.com", "icicidirect.com", "icicilombard.com"},
    "axis": {"axisbank.com", "axismf.com"},
    "pnb": {"pnbindia.in"},
    "kotak": {"kotak.com", "kotaksecurities.com"},
    "canara": {"canarabank.com"},
    "paytm": {"paytm.com", "paytm.me"},
    "phonepe": {"phonepe.com", "phon.pe"},
    "gpay": {"google.com"},
    "amazon": {"amazon.in", "amazon.com", "amzn.in", "amzn.to"},
    "flipkart": {"flipkart.com", "fkrt.it"},
    "myntra": {"myntra.com"},
    "jio": {"jio.com"},
    "airtel": {"airtel.in"},
    "delhivery": {"delhivery.com"},
    "bluedart": {"bluedart.com"},
    "dtdc": {"dtdc.in", "dtdc.com"},
    "irctc": {"irctc.co.in", "irctc.com"},
    "netflix": {"netflix.com"},
    "whatsapp": {"whatsapp.com", "wa.me"},
    "epfo": {"epfindia.gov.in"},
    "uidai": {"uidai.gov.in"},
    "parivahan": {"parivahan.gov.in"},
    "incometax": {"incometax.gov.in"},
    "fedex": {"fedex.com"},
    "indiapost": {"indiapost.gov.in"},
}
KNOWN = set().union(*OFFICIAL.values()) | {
    "google.com", "youtube.com", "swiggy.com", "zomato.com", "bigbasket.com", "makemytrip.com",
    "npci.org.in", "rbi.org.in", "zerodha.com", "groww.in", "linkedin.com", "microsoft.com",
}
SHORTENERS = {"bit.ly", "cutt.ly", "tinyurl.com", "is.gd", "rb.gy", "t.ly", "t.co", "bit.do",
              "rebrand.ly", "tiny.cc", "short.gy", "shrtco.de", "bitly.ws", "goo.gl", "ow.ly"}
CHAT = {"wa.me", "t.me", "telegram.me"}
CHEAP_ENDINGS = {"xyz", "top", "club", "online", "site", "shop", "live", "click", "icu", "buzz",
                 "vip", "tk", "ml", "cf", "ga", "info", "link", "app"}
LOOKALIKE = str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s"})


def _brand_in(host: str) -> str | None:
    """A brand named in the address, also when written with swapped letters such as amaz0n."""
    for word in re.split(r"[.\-_]", host):
        plain = word.translate(LOOKALIKE)
        for brand in OFFICIAL:
            if word == brand or plain == brand:
                return brand
            if len(brand) >= 5 and (brand in plain or (
                abs(len(plain) - len(brand)) <= 1
                and SequenceMatcher(None, plain, brand).ratio() > 0.85
            )):
                return brand
            if len(brand) < 5 and re.match(rf"{brand}(kyc|bank|card|yono|net|update|pay)", plain):
                return brand
    return None


def check_link(url: str) -> dict:
    """Return {"link", "site", "risk": "high" | "unknown" | "low", "reasons": [...]}"""
    address = url if "://" in url else f"http://{url}"
    try:
        parts = urlsplit(address)
        host = (parts.hostname or "").lower().removeprefix("www.")
    except ValueError:
        host = ""
    if not host:
        return {"link": url, "site": "", "risk": "high", "reasons": ["The address is malformed."]}

    if host.endswith(".apk"):
        return {"link": url, "site": host, "risk": "high", "reasons": [
            "This is an Android app file from outside the Play Store. It can harm your phone."]}

    pieces = _extract(host)
    site = pieces.top_domain_under_public_suffix or host
    result = {"link": url, "site": site}
    if host.endswith(RESERVED):
        ending = next(e for e in RESERVED if host.endswith(e))
        return result | {"risk": "low", "reasons": [
            f"{host} ends in {ending}, which only registered organisations can use."]}

    high = []
    if "@" in parts.netloc:
        high.append(f"The address hides its real site, which is {site}.")
    if re.fullmatch(r"[\d.]+", host):
        high.append("It uses a bare number instead of a website name.")
    if "xn--" in host:
        high.append("It uses look-alike letters from another alphabet.")
    if parts.path.lower().endswith(".apk"):
        high.append("It downloads an Android app from outside the Play Store.")
    if site in KNOWN and not high:
        return result | {"risk": "low", "reasons": [f"{site} is a known official website."]}
    brand = _brand_in(host)
    if brand and site not in OFFICIAL[brand]:
        high.append(f"It uses the name {brand.upper()}, but {site} is not its official website.")
    if high:
        return result | {"risk": "high", "reasons": high}

    reasons = []
    if site in SHORTENERS:
        reasons.append(f"{site} is a link shortener, so the real website is hidden.")
    if site in CHAT:
        reasons.append("It opens a private chat with a stranger, not a website.")
    if pieces.suffix.split(".")[-1] in CHEAP_ENDINGS:
        reasons.append(f"The ending .{pieces.suffix} is cheap to register and common in scams.")
    return result | {"risk": "unknown", "reasons": reasons or [
        f"{site} is not on the list of known official websites."]}

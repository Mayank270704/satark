"""Cleaning text: hiding private details, and turning messages into what the model sees."""

import re
import unicodedata

URL = re.compile(
    r"(?:https?://|www\.)[^\s<>\"']+"
    r"|(?<![@\w.-])(?:[a-z0-9-]+\.)+(?:com|in|net|org|xyz|top|co|info|online|site|shop|club|live|"
    r"me|ly|gd|cc|ink|link|click|app|io|gl|gy|apk|vip|icu|buzz|tk|ml|cf|ga|bank)\b(?:/[^\s<>\"']*)?",
    re.IGNORECASE,
)
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
UPI = re.compile(r"\b[\w.-]{2,}@[a-z]{2,}\b(?!\.)", re.IGNORECASE)
CARD = re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")
AADHAAR = re.compile(r"(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)")
PHONE = re.compile(r"(?<!\d)(?:\+?91[ -]?|0)?[6-9]\d{4}[ -]?\d{5}(?!\d)")
PAN = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
ACCOUNT = re.compile(r"(?<!\d)\d{9,18}(?!\d)")
OTP = re.compile(
    r"\b(?P<code>\d{4,8})(?=\s+(?:is|hai)\b[^.]{0,30}\b(?:otp|code|pin)\b)"
    r"|(?<=otp is )\d{4,8}|(?<=otp: )\d{4,8}|(?<=code is )\d{4,8}|(?<=otp hai )\d{4,8}",
    re.IGNORECASE,
)


def tidy(text: str) -> str:
    """Normalise look-alike characters and drop invisible ones used to dodge filters."""
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text if unicodedata.category(c) not in {"Cf", "Cc"} or c == "\n"
                   or c == "\u200d")
    return re.sub(r"[ \t]+", " ", text).strip()


def redact(text: str) -> str:
    """Replace private details before a message is stored, logged or sent to an LLM.

    Links stay readable, because checking them is the point. The part after "?" is removed, since it
    can carry a personal token.
    """
    links: list[str] = []

    def keep(match: re.Match) -> str:
        links.append(match.group().split("?")[0])
        return f"\x00{len(links) - 1}\x00"

    text = EMAIL.sub("[email]", text)
    text = URL.sub(keep, text)
    for pattern, label in ((CARD, "[card number]"), (AADHAAR, "[id number]"), (PHONE, "[phone]"),
                           (PAN, "[PAN]"), (ACCOUNT, "[account number]"), (OTP, "[code]"),
                           (UPI, "[UPI id]")):
        text = pattern.sub(label, text)
    return re.sub(r"\x00(\d+)\x00", lambda m: links[int(m.group(1))], text)


def find_links(text: str) -> list[str]:
    """Every link in the message, in order and without repeats."""
    found = (m.group().rstrip(".,;:!?)]}") for m in URL.finditer(EMAIL.sub(" ", text)))
    return list(dict.fromkeys(found))


def for_model(text: str) -> str:
    """Mask details that identify one message rather than a kind of message."""
    text = tidy(text)
    text = EMAIL.sub(" emailtoken ", text)
    text = URL.sub(" urltoken ", text)
    text = re.sub(r"\[(?:phone|account number|card number|id number|code)\]", " 000000 ", text)
    text = re.sub(r"\d", "0", text)
    text = re.sub(r"0{5,}", "00000", text)
    return re.sub(r"\s+", " ", text).strip().lower()

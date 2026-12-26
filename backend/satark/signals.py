"""Warning signs found by fixed rules. Each one points at the exact words that triggered it.

A scam always wants something: money, a code, an app installed, a click or a call. The model can
be wrong about tone, so it needs one of these requests before Satark says "high risk".
"""

import re
from dataclasses import asdict, dataclass

ANY_CASE = re.IGNORECASE
NEVER = r"(?:do not|don't|dont|never|not to|mat|nahi|nahin|kabhi bhi|without)"


@dataclass(frozen=True)
class Sign:
    name: str
    quote: str
    why: str
    strong: bool


RULES: list[tuple[str, bool, str, re.Pattern]] = [
    ("asks_for_code", True, "It asks for an OTP, PIN or CVV. No bank or company needs these from you.",
     re.compile(r"(?:share|send|tell|provide|give|forward|submit|enter|reply with|bhej\w*|bata\w*|"
                r"daal\w*|dal do)\b[^.!?\n]{0,40}\b(?:otp|pin|cvv|password|9 digit code)\b|"
                r"\b(?:otp|pin|cvv|password)\b[^.!?\n]{0,30}\b(?:share kar\w*|bhej\w*|bata\w*|"
                r"daal\w*|dal do|submit kar\w*)", ANY_CASE)),
    ("remote_app", True, "It wants you to install an app that can control or read your phone.",
     re.compile(r"\b(?:any ?desk|team ?viewer|quick ?support|rustdesk|remote (?:assist|app|support))"
                r"\b|\b[\w-]*\.apk\b", ANY_CASE)),
    ("pay_first", True, "It asks you to pay before you get something. That is a common trick.",
     re.compile(r"\b(?:registration|processing|joining|security|verification|customs?|refundable|"
                r"clearance|token)\s+(?:fee|fees|charge|charges|deposit|amount|duty)\b|"
                r"\bpay\b[^.!?\n]{0,30}\bto (?:reschedule|release|confirm|claim|receive|unlock)\b|"
                r"(?:शुल्क|फीस) जमा", ANY_CASE)),
    ("fake_authority", True, "Police, CBI and customs never arrest people or take money over a call.",
     re.compile(r"\bdigital arrest\b|\barrest warrant\b|\bstay on (?:the )?(?:video )?call\b|"
                r"\bcall cut mat\b|\brbi safe account\b|\bsafe account\b|"
                r"\b(?:cbi|ncb|narcotics|cyber cell|enforcement directorate)\b[^.\n]{0,80}"
                r"\b(?:parcel|case|warrant|officer|drugs)\b", ANY_CASE)),
    ("prize", True, "You cannot win a lottery you never entered.",
     re.compile(r"\b(?:lucky draw|lottery|kbc|jackpot|won|winner|jeete?|prize)\b[^.\n]{0,60}"
                r"(?:lakh|crore|rs\.?|₹|inr|car|iphone|cash|prize|claim)|लॉटरी|इनाम", ANY_CASE)),
    ("sure_profit", True, "Nobody can guarantee profit. Real advisers are not allowed to promise it.",
     re.compile(r"\bguaranteed\b[^.\n]{0,25}\b(?:return|profit|income|earning)s?\b|"
                r"\b(?:sure ?shot|double (?:your )?money|get double|paisa double|risk ?free profit)\b"
                r"|\b\d{2,3}% (?:guaranteed )?(?:profit|return)s?\b", ANY_CASE)),
    ("easy_job", True, "Paying strangers to like videos or rate hotels is a known task scam.",
     re.compile(r"\b(?:like|rate|review|subscribe)\w*\b[^.\n]{0,40}\b(?:earn|kama\w*|paid|per day|"
                r"daily)\b|\bearn\b[^.\n]{0,40}\b(?:per day|daily|every day|from home)\b|"
                r"\bghar baithe\b|\bpart[ -]?time job\b", ANY_CASE)),
    ("receive_with_pin", True, "You never enter a UPI PIN or scan a QR code to receive money.",
     re.compile(r"\b(?:scan|qr|upi pin)\b[^.\n]{0,60}\b(?:receive|refund|cashback|credit|get)\b|"
                r"\b(?:receive|refund|cashback)\b[^.\n]{0,60}\b(?:scan|qr code|upi pin)\b", ANY_CASE)),
    ("threat_block", False, "It threatens to block or cut off something to make you panic.",
     re.compile(r"\b(?:block|suspend|deactivat|disconnect|dis-connect|terminat|clos|expir|band|kaat|"
                r"kat|freez)\w*\b[^.\n]{0,40}\b(?:today|tonight|24 ?h\w*|immediately|within|aaj|"
                r"turant|now|night)\b|\b(?:today|tonight|aaj|24 ?h\w*)\b[^.\n]{0,45}\b(?:block|"
                r"suspend|disconnect|dis-connect|clos|band|kaat|kat)\w*\b|काट दी|बंद हो जाएगा", ANY_CASE)),
    ("urgency", False, "It rushes you so that you do not stop to check.",
     re.compile(r"\b(?:urgent\w*|immediately|turant|jaldi se|act now|last chance|abhi ke abhi|"
                r"within \d+ ?(?:h|hour|min)\w*)\b|तुरंत", ANY_CASE)),
    ("kyc_update", False, "Banks do not ask you to update KYC or PAN through a message.",
     re.compile(r"\b(?:update|complete|verify|link)\b[^.\n]{0,30}\b(?:kyc|pan|aadhaar)\b|"
                r"\b(?:kyc|pan(?: card)?|aadhaar)\b[^.\n]{0,30}\b(?:update|verify|pending|expire\w*|"
                r"suspend\w*|link nahi|not updated?)\b|KYC अपडेट", ANY_CASE)),
    ("money_from_family", False, "People pretend to be family with a new number and an emergency.",
     re.compile(r"\b(?:new number|phone (?:is )?(?:broken|lost)|naya number|toot gaya|accident|hospital)\b[^\n]{0,90}"
                r"\b(?:send|need|bhej\w*|zarurat|paise|money|rs)\b", ANY_CASE)),
    ("send_back", False, "Check your own bank balance before you 'return' any money.",
     re.compile(r"\b(?:galti se|by mistake|wrongly sent)\b[^\n]{0,80}\b(?:wapas|return|send back|"
                r"refund|bhej)\b", ANY_CASE)),
    ("secrecy", False, "Being told to keep it secret is a strong sign of fraud.",
     re.compile(r"\b(?:do not tell|don't tell|kisi ko mat|ko mat batana|keep (?:it|this) secret)\b",
                ANY_CASE)),
]
NEGATED = {"asks_for_code"}


def find_signs(text: str) -> list[Sign]:
    signs = []
    for name, strong, why, pattern in RULES:
        for match in pattern.finditer(text):
            before = text[max(0, match.start() - 30):match.end()].rstrip()
            if name in NEGATED and re.search(rf"\b{NEVER}\b[^.,;!?\n]*$", before, ANY_CASE):
                continue  # "never share your OTP" is good advice, not a trick
            signs.append(Sign(name, match.group().strip(), why, strong))
            break
    return signs


def as_dicts(signs: list[Sign]) -> list[dict]:
    return [asdict(s) for s in signs]

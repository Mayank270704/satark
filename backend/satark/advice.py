"""What to do next. The steps are fixed text, because wrong advice here could cost someone money."""

SITUATIONS = ["nothing", "clicked", "shared", "installed", "paid"]

# Which official advice belongs to which kind of scam.
SOURCES = {
    "bank_or_kyc": ["bank-in", "phishing"],
    "electricity": ["electricity"],
    "job": ["jobs"],
    "police_or_customs": ["digital-arrest", "parcel-police"],
    "upi_or_refund": ["upi-pin"],
    "investment": ["investment"],
    "lottery": ["phishing"],
    "loan": ["loans"],
    "family_emergency": ["upi-pin"],
    "app_install": ["apk", "screen-sharing"],
    "delivery": ["phishing"],
    "sim": ["sim"],
    "other_scam": ["phishing"],
}

STEPS = {
    "en": {
        "nothing_low": [
            "You do not need to do anything because of this check.",
            "Satark reads only the text. If you did not expect the message, check with the sender "
            "in another way before you pay or share anything.",
        ],
        "nothing_spam": [
            "It looks like unwanted advertising. No trick was found in it, but do not trust it "
            "just because it names a company.",
            "Do not open its link. If you want the offer, open the company's own app or type its "
            "website yourself.",
            "Be extra careful with adverts for loans, betting and quick money.",
            "To stop such messages, block the sender or turn on Do Not Disturb by calling 1909.",
        ],
        "nothing": [
            "Do not click, reply, call back or pay.",
            "To check if it is true, open the company's own app or type its website yourself.",
            "Block the sender, and report the message on Chakshu at sancharsaathi.gov.in.",
        ],
        "clicked": [
            "Close the page and do not type anything into it.",
            "If a file was downloaded, delete it without opening it.",
            "If you typed a password there, change it now from the official app.",
            "Watch your bank messages for the next few days.",
        ],
        "shared": [
            "Call your bank now, on the number printed on your card, and ask them to block the "
            "card and net banking.",
            "Change your bank password and UPI PIN from the official app.",
            "If any money has gone, call 1930 at once.",
        ],
        "installed": [
            "Turn off mobile data and Wi-Fi on that phone now.",
            "Use another phone to call your bank and ask them to block payments.",
            "Remove the app. If it will not go, back up your photos and factory reset the phone.",
            "Change your bank and email passwords from a different device.",
        ],
        "paid": [
            "Call 1930 now. Reporting quickly gives the best chance of stopping the money.",
            "Call your bank, tell them it was a fraud and ask for a complaint number.",
            "Report it at cybercrime.gov.in and save the acknowledgement number.",
            "Keep the messages, numbers and payment screenshots. Do not pay anyone who promises to "
            "get the money back.",
        ],
    },
    "hi": {
        "nothing_low": [
            "Is check ke hisaab se aapko kuch karne ki zarurat nahi hai.",
            "Satark sirf text padhta hai. Agar message ki ummeed nahi thi, to paise dene ya kuch "
            "share karne se pehle bhejne wale se kisi aur tareeke se pooch lein.",
        ],
        "nothing_spam": [
            "Ye advertising lagti hai. Isme koi dhokha nahi mila, par sirf company ka naam dekh "
            "kar bharosa na karein.",
            "Iska link na kholein. Offer chahiye to company ka apna app kholein ya website khud "
            "type karein.",
            "Loan, betting aur jaldi paise kamane wale ads se khaas savdhan rahein.",
            "Aise messages rokne ke liye sender ko block karein ya 1909 par call karke Do Not "
            "Disturb chalu karein.",
        ],
        "nothing": [
            "Link par click na karein, reply na karein, call na karein aur paise na bhejein.",
            "Sach jaanne ke liye company ka apna app kholein ya website khud type karein.",
            "Number block karein aur sancharsaathi.gov.in par Chakshu mein report karein.",
        ],
        "clicked": [
            "Page band karein aur usme kuch bhi type na karein.",
            "Agar koi file download hui hai to use bina khole delete karein.",
            "Agar password daala tha to official app se abhi badlein.",
            "Agle kuch din bank ke messages dhyan se dekhein.",
        ],
        "shared": [
            "Card par likhe number par bank ko abhi call karein, card aur net banking block "
            "karwayein.",
            "Official app se bank password aur UPI PIN badlein.",
            "Agar paise kat gaye hain to turant 1930 par call karein.",
        ],
        "installed": [
            "Us phone ka mobile data aur Wi-Fi abhi band karein.",
            "Dusre phone se bank ko call karke payments block karwayein.",
            "App hatayein. Agar na hate to photos ka backup lekar phone factory reset karein.",
            "Bank aur email ke password kisi dusre device se badlein.",
        ],
        "paid": [
            "Abhi 1930 par call karein. Jaldi report karne se paise rukne ka mauka sabse zyada "
            "hai.",
            "Bank ko call karein, fraud batayein aur complaint number lein.",
            "cybercrime.gov.in par report karein aur acknowledgement number sambhal kar rakhein.",
            "Messages, number aur payment ke screenshot rakhein. Paise wapas dilane ka vaada karne "
            "wale ko paise na dein.",
        ],
    },
}


def steps_for(situation: str, risk: str, language: str, spam: bool = False) -> list[str]:
    key = situation
    if situation == "nothing" and risk == "low":
        key = "nothing_spam" if spam else "nothing_low"
    return STEPS[language][key]

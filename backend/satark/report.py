"""A complaint draft for 1930, the bank or cybercrime.gov.in."""

from pydantic import BaseModel, Field


class Loss(BaseModel):
    """What the person fills in. Everything is optional and nothing is saved."""

    amount: str = Field("", max_length=30)
    when: str = Field("", max_length=60)
    paid_through: str = Field("", max_length=80)
    reference: str = Field("", max_length=60)
    contact: str = Field("", max_length=120)
    details: str = Field("", max_length=1500)


def draft_complaint(message: str, result: dict, loss: Loss) -> str:
    def value(text: str) -> str:
        return text.strip() or "[please fill in]"

    lines = [
        "Subject: Complaint about an online fraud", "",
        "I want to report an online fraud. The details are below.", "",
        f"Amount lost: {value(loss.amount)}",
        f"Date and time: {value(loss.when)}",
        f"Paid through (bank, UPI app or card): {value(loss.paid_through)}",
        f"Transaction or UTR number: {value(loss.reference)}",
        f"Number, UPI ID or account of the fraudster: {value(loss.contact)}", "",
        "What happened:", value(loss.details), "",
        "The message I received (private details removed):", f'"{message}"',
    ]
    links = [link["link"] for link in result.get("links", [])]
    if links:
        lines += ["", "Links in the message (do not open them):", *links]
    lines += [
        "", "I request you to register this complaint, try to stop the money and give me an "
        "acknowledgement number.", "",
        "Name: [please fill in]", "Mobile number: [please fill in]",
    ]
    return "\n".join(lines)

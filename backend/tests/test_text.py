import pytest

from satark.text import find_links, redact, tidy


@pytest.mark.parametrize(("text", "secret", "label"), [
    ("Call 9876543210 now", "9876543210", "[phone]"),
    ("Call +91 98765 43210 now", "98765", "[phone]"),
    ("Card 4111 1111 1111 1111 blocked", "4111", "[card number]"),
    ("Aadhaar 1234 5678 9012 linked", "5678", "[id number]"),
    ("PAN ABCDE1234F pending", "ABCDE1234F", "[PAN]"),
    ("A/c 12345678901 debited", "12345678901", "[account number]"),
    ("482913 is your OTP", "482913", "[code]"),
    ("Mail riya.k@example.com", "riya.k", "[email]"),
    ("Pay to riya.k@okaxis", "riya.k", "[UPI id]"),
])
def test_private_details_are_hidden(text, secret, label):
    hidden = redact(text)
    assert secret not in hidden
    assert label in hidden


def test_links_survive_without_their_personal_part():
    assert redact("Open http://sbi-kyc.xyz/9876543210?user=riya") == (
        "Open http://sbi-kyc.xyz/9876543210")


def test_amounts_stay_readable():
    assert redact("Rs 3000 per day") == "Rs 3000 per day"


def test_links_are_found_once_without_punctuation():
    text = "Go to bit.ly/abc, then bit.ly/abc. Or www.sbi.co.in!"
    assert find_links(text) == ["bit.ly/abc", "www.sbi.co.in"]


def test_invisible_characters_are_dropped():
    assert tidy("O\u200bT\u200bP") == "OTP"

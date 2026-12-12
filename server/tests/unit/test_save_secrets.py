"""Profile and lead text cannot carry a PAN, Aadhaar, card number, CVV, or OTP."""

from cardagent.tools.saves import contains_secret


def test_phone_is_allowed_and_secrets_are_not() -> None:
    assert contains_secret("+919876543210", key="phone_e164") is False
    assert contains_secret("Ada Sharma") is False
    assert contains_secret("PAN ABCDE1234F") is True
    assert contains_secret("Aadhaar 1234 5678 9012") is True
    assert contains_secret("OTP 123456") is True
    assert contains_secret("cvv 123") is True
    assert contains_secret({"display_name": "Ada", "goals": ["cashback"]}) is False

"""Indian mobile numbers are the customer identifier."""

from cardagent.memory.phone import indian_mobile_e164


def test_indian_mobile_accepts_common_forms() -> None:
    assert indian_mobile_e164("98765 43210") == "+919876543210"
    assert indian_mobile_e164("09876543210") == "+919876543210"
    assert indian_mobile_e164("+91 98765 43210") == "+919876543210"


def test_indian_mobile_rejects_other_numbers() -> None:
    assert indian_mobile_e164("1234567890") is None
    assert indian_mobile_e164("98765") is None
    assert indian_mobile_e164("") is None

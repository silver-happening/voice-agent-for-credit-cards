"""Admission cap and per-IP-hash rate limit. No raw addresses are stored."""

from __future__ import annotations

from cardagent.transport.admission import AdmissionController
from cardagent.transport.ids import hash_ip, is_uuid7, uuid7


def test_capacity_refuses_without_queueing() -> None:
    admission = AdmissionController(max_concurrent=2, rate_per_hour=10)
    assert admission.try_admit("a").allowed
    assert admission.try_admit("b").allowed
    refused = admission.try_admit("c")
    assert not refused.allowed
    assert refused.error == "capacity"
    assert admission.in_use == 2
    admission.release()
    assert admission.try_admit("c").allowed


def test_rate_limit_is_per_hash_and_does_not_use_a_slot() -> None:
    clock = {"now": 0.0}

    def now() -> float:
        return clock["now"]

    admission = AdmissionController(max_concurrent=10, rate_per_hour=2, clock=now)
    assert admission.try_admit("hash-a").allowed
    admission.release()
    assert admission.try_admit("hash-a").allowed
    admission.release()
    refused = admission.try_admit("hash-a")
    assert refused.error == "rate_limited"
    assert admission.in_use == 0
    assert admission.try_admit("hash-b").allowed


def test_zero_rate_does_not_limit_starts() -> None:
    admission = AdmissionController(max_concurrent=10, rate_per_hour=0)
    for _ in range(30):
        decision = admission.try_admit("hash")
        assert decision.allowed
        admission.release()
    assert admission.in_use == 0


def test_zero_rate_and_zero_capacity_do_not_refuse() -> None:
    admission = AdmissionController(max_concurrent=0, rate_per_hour=0)
    for _ in range(21):
        decision = admission.try_admit("hash")
        assert decision.allowed
        assert decision.error is None
    assert admission.in_use == 21


def test_rate_window_slides() -> None:
    clock = {"now": 0.0}

    def now() -> float:
        return clock["now"]

    admission = AdmissionController(max_concurrent=10, rate_per_hour=1, clock=now)
    assert admission.try_admit("hash").allowed
    admission.release()
    assert admission.try_admit("hash").error == "rate_limited"
    clock["now"] = 3600.0
    assert admission.try_admit("hash").allowed


def test_ip_hash_hides_the_address() -> None:
    address = "203.0.113.10"
    digest = hash_ip(address, "salt")
    assert digest == hash_ip(address, "salt")
    assert digest != hash_ip(address, "other-salt")
    assert digest != hash_ip("203.0.113.11", "salt")
    assert address not in digest
    assert len(digest) == 64


def test_uuid7_matches_the_call_id_pattern() -> None:
    value = uuid7()
    assert is_uuid7(value)
    assert not is_uuid7("11111111-1111-4111-8111-111111111111")

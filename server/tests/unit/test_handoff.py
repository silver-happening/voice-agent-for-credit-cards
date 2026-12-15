"""Which queue a request goes to, and which documents the email names."""

from __future__ import annotations

from cardagent.contracts.call_schema import StageReached
from cardagent.contracts.customer_profile_schema import CustomerProfile
from cardagent.conversation.nodes import allowed_tools
from cardagent.pipeline.live import _contract_tools
from cardagent.tools.handoff import FORWARD_KINDS, KINDS, QUEUES, required_documents


def _profile(**fields: object) -> CustomerProfile:
    payload = {
        "customer_id": "0190a1b2-c3d4-7e5f-8a6b-0123456789ab",
        "source": "web_lead",
        "holds_hdfc_card": False,
        "updated_at": "2026-12-14T00:00:00Z",
        **fields,
    }
    return CustomerProfile.model_validate(payload)


def test_every_kind_goes_to_a_known_queue() -> None:
    assert {spec.queue for spec in KINDS.values()} <= set(QUEUES)
    assert set(QUEUES) == {spec.queue for spec in KINDS.values()}


def test_forward_request_lists_every_kind_except_apply_and_callback() -> None:
    schema = _contract_tools()["forward_request"]
    allowed = set(schema["parameters"]["properties"]["kind"]["enum"])
    assert allowed == set(FORWARD_KINDS)
    assert "apply" not in allowed and "callback" not in allowed


def test_forward_request_asks_for_no_contact_consent() -> None:
    schema = _contract_tools()["forward_request"]
    assert "consent_contact" not in schema["parameters"]["properties"]
    assert "consent_contact" not in _contract_tools()["capture_lead"]["parameters"]["properties"]


def test_documents_follow_employment_and_never_ask_an_existing_holder_again() -> None:
    salaried = required_documents(_profile(employment_type="salaried"))
    assert any("salary slips" in item for item in salaried)
    self_employed = required_documents(_profile(employment_type="self_employed"))
    assert any("income-tax return" in item for item in self_employed)
    unknown = required_documents(_profile(employment_type="homemaker"))
    assert any("specialist will say" in item for item in unknown)
    holder = required_documents(_profile(holds_hdfc_card=True))
    assert not any("Identity proof" in item for item in holder)


def test_the_phone_is_optional_on_lead_and_callback() -> None:
    tools = _contract_tools()
    for name in ("capture_lead", "schedule_callback"):
        assert "phone" not in tools[name]["parameters"]["required"]


def test_forward_request_is_open_at_every_stage() -> None:
    for stage in StageReached:
        assert "forward_request" in allowed_tools(stage)

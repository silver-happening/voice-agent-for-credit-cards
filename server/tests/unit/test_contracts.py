"""Validate contract examples, tool schemas, and generated pydantic models."""

from __future__ import annotations

import importlib
import json
import re
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

ROOT = Path(__file__).resolve().parents[3]
SCHEMA_DIR = ROOT / "contracts" / "schemas"
EXAMPLE_DIR = ROOT / "contracts" / "examples"
TOOLS_PATH = ROOT / "contracts" / "tools.json"

SCHEMA_NAMES = [
    "money",
    "card-product",
    "kb-chunk",
    "retrieval-result",
    "customer-profile",
    "customer-fact",
    "lead",
    "callback",
    "call",
    "turn-metrics",
    "turn",
    "call-event",
    "guardrail-flag",
    "call-eval",
    "ui-server-message",
]

FIXTURE_KEYS = (
    "blurb",
    "asked_live",
    "expected_outcome",
    "expected_top_card_id",
)

TOOL_NAMES = [
    "update_customer_profile",
    "recommend_cards",
    "check_eligibility",
    "list_cards",
    "get_card_details",
    "search_knowledge",
    "capture_lead",
    "schedule_callback",
    "set_consent",
    "end_call",
    "forward_request",
]

CUSTOMER = "01936b8e-7c1a-7d2e-8b3c-4d5e6f708192"
VISITOR = "01936b8e-7c1a-7d2f-9b3c-4d5e6f708193"
CALL = "01936b8e-8a10-7e21-9c4d-5e6f708192a3"
LEAD = "01936b8e-8a10-7e22-ab4d-5e6f708192a4"
CALLBACK = "01936b8e-8a10-7e23-8c4d-5e6f708192a5"
EVENT = "01936b8e-8a10-7e25-8c4d-5e6f708192a7"
TS = "2026-12-11T08:30:00Z"
UTC_OFFSET = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?\+00:00$")


def _registry() -> Registry:
    registry: Registry = Registry()
    for path in sorted(SCHEMA_DIR.glob("*.schema.json")):
        contents = json.loads(path.read_text(encoding="utf-8"))
        resource = Resource.from_contents(contents, default_specification=DRAFT202012)
        registry = registry.with_resource(path.resolve().as_uri(), resource)
    return registry


REGISTRY = _registry()


def _schema(name: str) -> dict:
    path = SCHEMA_DIR / f"{name}.schema.json"
    schema = json.loads(path.read_text(encoding="utf-8"))
    schema["$id"] = path.resolve().as_uri()
    return schema


def _validator(name: str) -> Draft202012Validator:
    return Draft202012Validator(
        _schema(name),
        registry=REGISTRY,
        format_checker=Draft202012Validator.FORMAT_CHECKER,
    )


def _example(name: str) -> object:
    return json.loads((EXAMPLE_DIR / f"{name}.json").read_text(encoding="utf-8"))


def _model(name: str):
    schema = json.loads((SCHEMA_DIR / f"{name}.schema.json").read_text(encoding="utf-8"))
    module_name = name.replace("-", "_") + "_schema"
    module = importlib.import_module(f"cardagent.contracts.{module_name}")
    return getattr(module, schema["title"])


def _normalize(value: object) -> object:
    if isinstance(value, str) and UTC_OFFSET.match(value):
        return value[: -len("+00:00")] + "Z"
    if isinstance(value, dict):
        return {key: _normalize(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_normalize(item) for item in value]
    return value


def _event(event_type: str, payload: dict) -> dict:
    return {
        "event_id": EVENT,
        "call_id": CALL,
        "ts": TS,
        "type": event_type,
        "payload": payload,
    }


@pytest.mark.parametrize("name", SCHEMA_NAMES)
def test_example_matches_schema(name: str) -> None:
    _validator(name).validate(_example(name))


def test_schema_and_example_sets_match() -> None:
    schemas = {path.name.removesuffix(".schema.json") for path in SCHEMA_DIR.glob("*.schema.json")}
    examples = {path.stem for path in EXAMPLE_DIR.glob("*.json")}
    assert schemas == set(SCHEMA_NAMES)
    assert examples == set(SCHEMA_NAMES)


@pytest.mark.parametrize("name", SCHEMA_NAMES)
def test_schema_is_draft_2020_12(name: str) -> None:
    raw = json.loads((SCHEMA_DIR / f"{name}.schema.json").read_text(encoding="utf-8"))
    assert raw["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    Draft202012Validator.check_schema(raw)


@pytest.mark.parametrize("name", SCHEMA_NAMES)
def test_pydantic_round_trip(name: str) -> None:
    example = _example(name)
    model = _model(name)
    dumped = model.model_validate(example).model_dump(mode="json", exclude_unset=True)
    normalized = _normalize(dumped)
    assert normalized == example
    _validator(name).validate(normalized)


def test_customer_profile_rejects_fixture_keys() -> None:
    schema = _schema("customer-profile")
    for key in FIXTURE_KEYS:
        assert key not in schema["properties"]
    profile = _example("customer-profile")
    assert isinstance(profile, dict)
    validator = _validator("customer-profile")
    for key in FIXTURE_KEYS:
        bad = dict(profile)
        bad[key] = "tester-only"
        with pytest.raises(ValidationError):
            validator.validate(bad)


def test_screen_pop_fields_and_empty_record() -> None:
    properties = _schema("customer-profile")["properties"]
    for key in ("source", "holds_hdfc_card", "offer", "open_case", "dnd_banking"):
        assert key in properties
    empty = {
        "customer_id": CUSTOMER,
        "source": "empty",
        "holds_hdfc_card": False,
        "updated_at": TS,
    }
    _validator("customer-profile").validate(empty)
    with_case = dict(_example("customer-profile"))
    assert isinstance(with_case, dict)
    with_case["open_case"] = {
        "type": "complaint",
        "summary": "Charge not recognised on the last statement.",
    }
    with_case["dnd_banking"] = True
    with_case["offer"] = {"card_id": "example-cashback", "kind": "upgrade"}
    _validator("customer-profile").validate(with_case)


def test_unpublished_card_fee_may_be_null() -> None:
    card = dict(_example("card-product"))
    assert isinstance(card, dict)
    card["joining_fee"] = None
    card["note"] = "Joining fee was not on the public page."
    _validator("card-product").validate(card)


def test_stored_lead_requires_consent() -> None:
    lead = dict(_example("lead"))
    assert isinstance(lead, dict)
    lead["consent_contact"] = False
    with pytest.raises(ValidationError):
        _validator("lead").validate(lead)


def test_tools_match_the_agent_tool_list() -> None:
    document = json.loads(TOOLS_PATH.read_text(encoding="utf-8"))
    tools = document["tools"]
    names = [tool["function"]["name"] for tool in tools]
    assert names == TOOL_NAMES
    for tool in tools:
        assert tool["type"] == "function"
        parameters = tool["function"]["parameters"]
        assert parameters["type"] == "object"
        assert parameters["additionalProperties"] is False
        Draft202012Validator.check_schema(parameters)


def test_tool_partial_profile_omits_ids() -> None:
    document = json.loads(TOOLS_PATH.read_text(encoding="utf-8"))
    tools = {tool["function"]["name"]: tool["function"]["parameters"] for tool in document["tools"]}
    profile = _schema("customer-profile")["properties"]
    fields = tools["update_customer_profile"]["properties"]["fields"]
    overrides = tools["recommend_cards"]["properties"]["profile_overrides"]
    assert set(fields["properties"]) == set(profile) - {"customer_id", "visitor_id", "updated_at"}
    assert fields["properties"] == overrides["properties"]
    for key, prop in fields["properties"].items():
        assert prop == profile[key]
    for key in FIXTURE_KEYS:
        assert key not in fields["properties"]


def test_tool_argument_examples() -> None:
    document = json.loads(TOOLS_PATH.read_text(encoding="utf-8"))
    tools = {tool["function"]["name"]: tool["function"]["parameters"] for tool in document["tools"]}
    calls = {
        "update_customer_profile": {"fields": {"preferred_language": "en"}},
        "recommend_cards": {},
        "check_eligibility": {"card_id": "example-cashback"},
        "list_cards": {"query": "millennia", "limit": 5},
        "get_card_details": {"card_id": "example-cashback", "fields": ["annual_fee"]},
        "search_knowledge": {"query": "annual fee", "card_id": "example-cashback"},
        "capture_lead": {
            "card_id": "example-cashback",
            "full_name": "Example Customer",
            "phone": "+919876543210",
            "consent_contact": True,
        },
        "schedule_callback": {
            "phone": "+919876543210",
            "preferred_time_text": "tomorrow at 5 pm",
            "timezone": "Asia/Kolkata",
        },
        "set_consent": {"recording": False},
        "end_call": {"reason": "agent_end"},
        "forward_request": {
            "kind": "credit_limit",
            "summary": "Asked what limit to expect.",
            "consent_contact": True,
        },
    }
    assert set(calls) == set(TOOL_NAMES)
    for name, arguments in calls.items():
        Draft202012Validator(tools[name]).validate(arguments)
    with pytest.raises(ValidationError):
        Draft202012Validator(tools["set_consent"]).validate({})
    with pytest.raises(ValidationError):
        Draft202012Validator(tools["capture_lead"]).validate(
            {
                "card_id": "example-cashback",
                "full_name": "Example Customer",
                "phone": "+14155552671",
                "consent_contact": True,
            }
        )


def test_every_call_event_type() -> None:
    flag = _example("guardrail-flag")
    payloads = {
        "call.started": {"visitor_id": VISITOR, "customer_id": CUSTOMER},
        "call.ended": {"end_reason": "agent_end", "outcome": "info_only"},
        "turn.user_final": {"index": 0, "text": "Hello"},
        "turn.assistant_started": {"index": 1},
        "turn.assistant_completed": {"index": 1, "text": "Hi", "spoken_text": "Hi"},
        "turn.interrupted": {"spoken_text": "The fee", "unspoken_text": " is four ninety nine."},
        "stage.changed": {"stage": "greeting"},
        "tool.called": {"name": "end_call", "arguments": {"reason": "agent_end"}},
        "tool.result": {"name": "end_call", "ok": True, "data": {}},
        "guardrail.triggered": flag,
        "retrieval.done": {
            "chunk_ids": ["faq-example-annual-fee"],
            "latency_ms": 12,
            "speculative_hit": False,
        },
        "card.recommended": {
            "card_id": "example-cashback",
            "kind": "new_card",
            "eligibility_status": "likely_eligible",
            "fit_reasons": ["Spend matches online shopping."],
        },
        "lead.captured": {"lead_id": LEAD, "card_id": "example-cashback"},
        "callback.scheduled": {"callback_id": CALLBACK, "scheduled_for": "2026-12-12T11:30:00Z"},
        "error": {"code": "sarvam_credits_exhausted", "message": "Sarvam returned 402."},
    }
    catalog = (ROOT / "contracts" / "events.md").read_text(encoding="utf-8")
    validator = _validator("call-event")
    for event_type, payload in payloads.items():
        assert f"`{event_type}`" in catalog
        validator.validate(_event(event_type, payload))
    refused = _event(
        "tool.result",
        {
            "name": "capture_lead",
            "ok": False,
            "error": {
                "code": "disclosures_missing",
                "message_for_agent": "State the annual fee and the interest rate.",
            },
        },
    )
    validator.validate(refused)
    with pytest.raises(ValidationError):
        validator.validate(_event("recording.deleted", {}))


def test_every_ui_server_message() -> None:
    validator = _validator("ui-server-message")
    messages = [
        _example("ui-server-message"),
        {"type": "stage", "stage": "recommend"},
        {"type": "lead_captured", "lead_id": LEAD},
        {"type": "callback_scheduled", "scheduled_for": "2026-12-12T11:30:00Z"},
        {"type": "call_ending", "reason": "agent_end"},
    ]
    for message in messages:
        validator.validate(message)


def test_shared_enums_agree() -> None:
    call = _schema("call")["properties"]
    evaluation = _schema("call-eval")["properties"]
    ui_variants = _schema("ui-server-message")["oneOf"]
    event_variants = _schema("call-event")["oneOf"]
    tools = json.loads(TOOLS_PATH.read_text(encoding="utf-8"))
    end_call = next(tool for tool in tools["tools"] if tool["function"]["name"] == "end_call")

    def variant(variants: list[dict], const: str) -> dict:
        for item in variants:
            if item["properties"]["type"]["const"] == const:
                return item
        raise AssertionError(const)

    stage_message = variant(ui_variants, "stage")
    ending = variant(ui_variants, "call_ending")
    stage_event = variant(event_variants, "stage.changed")
    ended = variant(event_variants, "call.ended")
    stage_payload = stage_event["properties"]["payload"]["properties"]
    ended_payload = ended["properties"]["payload"]["properties"]
    end_call_reason = end_call["function"]["parameters"]["properties"]["reason"]
    assert call["stage_reached"]["enum"] == stage_message["properties"]["stage"]["enum"]
    assert call["stage_reached"]["enum"] == stage_payload["stage"]["enum"]
    assert call["end_reason"]["enum"] == ending["properties"]["reason"]["enum"]
    assert call["end_reason"]["enum"] == end_call_reason["enum"]
    assert call["end_reason"]["enum"] == ended_payload["end_reason"]["enum"]
    assert call["outcome"]["enum"] == evaluation["outcome"]["enum"]
    assert call["outcome"]["enum"] == ended_payload["outcome"]["enum"]

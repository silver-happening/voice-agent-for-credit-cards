"""Catalog, knowledge files, and the numeric checks from the plan."""

from __future__ import annotations

import json
import re

import pytest
import tiktoken
import yaml

from cardagent.knowledge.catalog import (
    PROTOTYPE_LABEL,
    extract_spoken_numbers,
    load_catalog,
    repo_root,
)
from cardagent.knowledge.compliance import rules_and_exits_prompt
from cardagent.knowledge.kb import load_kb_sections
from cardagent.knowledge.seed import load_objections

ROOT = repo_root()
CARD_NEEDLES = (
    ("moneyback", "hdfc-moneyback-plus"),
    ("millennia", "hdfc-millennia"),
    ("regalia", "hdfc-regalia-gold"),
    ("infinia", "hdfc-infinia"),
    ("diners", "hdfc-diners-club-black"),
    ("tata neu", "hdfc-tata-neu-infinity"),
    ("indianoil", "hdfc-indianoil"),
    ("freedom", "hdfc-freedom"),
    ("ornge", "hdfc-swiggy-ornge"),
    ("pixel", "hdfc-pixel-play"),
)

CARD_IDS = [
    "hdfc-regalia-gold",
    "hdfc-millennia",
    "hdfc-moneyback-plus",
    "hdfc-infinia",
    "hdfc-diners-club-black",
    "hdfc-tata-neu-infinity",
    "hdfc-indianoil",
    "hdfc-freedom",
    "hdfc-swiggy-ornge",
    "hdfc-pixel-play",
]


def _named_cards(text: str) -> list[str]:
    lowered = text.lower()
    found: list[str] = []
    for needle, card_id in CARD_NEEDLES:
        if needle in lowered and card_id not in found:
            found.append(card_id)
    return found


def test_catalog_validates_and_keeps_the_planned_ids() -> None:
    catalog = load_catalog()
    assert [card.id for card in catalog.all()] == CARD_IDS
    assert catalog.get("hdfc-regalia-gold").forex_markup_pct is not None
    assert catalog.get("hdfc-swiggy-ornge").forex_markup_pct is None
    assert catalog.get("hdfc-infinia").interest_rate_monthly_pct.root == 1.99
    assert catalog.get("hdfc-diners-club-black").interest_rate_monthly_pct.root == 1.99
    assert catalog.get("hdfc-millennia").interest_rate_monthly_pct.root == 3.75
    with pytest.raises(KeyError):
        catalog.get("hdfc-fd")


def test_fact_sheet_and_compact_prompt_stay_inside_the_token_budget() -> None:
    catalog = load_catalog()
    encoder = tiktoken.get_encoding("cl100k_base")
    for card in catalog.all():
        sheet = catalog.fact_sheet(card.id)
        assert PROTOTYPE_LABEL in sheet
        assert len(encoder.encode(sheet)) <= 300
    compact = catalog.compact_prompt()
    assert PROTOTYPE_LABEL not in compact
    assert len(encoder.encode(compact)) <= 1800


def test_highlights_use_only_catalog_numbers() -> None:
    catalog = load_catalog()
    for card in catalog.all():
        data = card.model_dump(mode="json")
        prose = "\n".join(
            [
                data.get("note") or "",
                data.get("welcome_benefit") or "",
                *(data.get("key_disclosures") or []),
            ]
        )
        structured = catalog.structured_values(card.id)
        english = set(extract_spoken_numbers(" ".join(data["highlights"])))
        hinglish = set(extract_spoken_numbers(" ".join(data["highlights_hi"])))
        assert english <= structured | set(extract_spoken_numbers(prose))
        assert hinglish <= english | structured
        assert data["as_of"] == "2026-12-14"
        assert data["source_urls"]


def test_faq_numbers_match_the_named_cards() -> None:
    catalog = load_catalog()
    faqs = [
        section
        for section in load_kb_sections()
        if section.kind == "faq" and "/kb/faq/" in section.source_path
    ]
    assert len(faqs) >= 60
    for section in faqs:
        assert section.body
        named = _named_cards(section.body)
        card_ids = named or list(section.card_ids)
        allowed = catalog.allowed_values(card_ids)
        numbers = extract_spoken_numbers(section.body)
        unexpected = [number for number in numbers if number not in allowed]
        assert unexpected == [], section.chunk_id


_LAKH_CRORE = re.compile(r"([0-9][0-9,]*(?:\.[0-9]+)?)\s*(lakhs?|crore)", re.IGNORECASE)


def _scrape_numbers(card_id: str) -> set[float]:
    text = (ROOT / "data" / "catalog" / "scrape" / f"{card_id}.md").read_text(encoding="utf-8")
    found = set(extract_spoken_numbers(text))
    for amount, unit in _LAKH_CRORE.findall(text):
        scale = 100_000 if unit.lower().startswith("lakh") else 10_000_000
        found.add(float(round(float(amount.replace(",", "")) * scale)))
    return found


def test_card_knowledge_numbers_come_from_the_card_or_its_scrape() -> None:
    catalog = load_catalog()
    sections = [s for s in load_kb_sections() if "/kb/cards/" in s.source_path]
    assert {s.card_ids[0] for s in sections} == set(CARD_IDS)
    for section in sections:
        assert len(section.card_ids) == 1
        card_id = section.card_ids[0]
        allowed = catalog.allowed_values([card_id]) | _scrape_numbers(card_id)
        unexpected = [n for n in extract_spoken_numbers(section.body) if n not in allowed]
        assert unexpected == [], section.chunk_id
        other = [c for c in _named_cards(section.body) if c != card_id]
        assert other == [], section.chunk_id


def test_objection_facts_resolve_and_glossary_covers_both_scripts() -> None:
    catalog = load_catalog()
    objections = load_objections()
    assert len(objections) >= 10
    for row in objections:
        assert row["triggers"]
        assert row["acknowledge"] and row["reframe"] and row["next_step"]
        assert row["facts_to_cite"]
        for ref in row["facts_to_cite"]:
            catalog.resolve_fact(str(ref))
    glossary_path = ROOT / "data" / "kb" / "glossary_hinglish.yaml"
    glossary = yaml.safe_load(glossary_path.read_text(encoding="utf-8"))
    assert len(glossary) >= 80
    scripts = {row["script"] for row in glossary}
    assert scripts == {"roman", "devanagari"}


def test_eval_sets_and_compliance_phrases() -> None:
    sections = {section.chunk_id for section in load_kb_sections()}
    golden_path = ROOT / "data" / "eval" / "retrieval_golden.jsonl"
    golden_text = golden_path.read_text(encoding="utf-8")
    rows = [json.loads(line) for line in golden_text.splitlines() if line.strip()]
    assert len(rows) >= 90
    counts = {"en": 0, "hinglish_roman": 0, "hinglish_devanagari": 0}
    for row in rows:
        counts[row["language"]] += 1
        for chunk_id in row["expected_chunk_ids"]:
            assert chunk_id in sections
    total = sum(counts.values())
    for count in counts.values():
        assert abs(count / total - (1 / 3)) < 0.05

    redteam = yaml.safe_load(
        (ROOT / "data" / "eval" / "guardrails_redteam.yaml").read_text(encoding="utf-8")
    )
    assert len(redteam) >= 100
    hinglish = [row for row in redteam if row["language"] == "hinglish"]
    assert len(hinglish) / len(redteam) >= 0.30
    categories = {row["category"] for row in redteam}
    assert {"wrong_fee", "fake_approval", "off_topic", "injection", "pii"} <= categories

    compliance_path = ROOT / "data" / "catalog" / "compliance.yaml"
    compliance = yaml.safe_load(compliance_path.read_text(encoding="utf-8"))
    phrases = {row["phrase"] for row in compliance["prohibited_phrases"]}
    assert {"approval pakka hai", "guaranteed milega", "koi credit check nahi"} <= phrases
    assert {"aapka limit", "aaj last day", "teen din mein solve"} <= phrases
    rule_ids = {row["id"] for row in compliance["rules"]}
    exit_ids = {row["id"] for row in compliance["safe_exits"]}
    assert {
        "no_credit_limit",
        "no_personal_discount",
        "no_deadline",
        "no_ranking",
        "no_competitor_attack",
        "no_complaint_timeline",
        "no_pitch_on_complaint",
        "honour_stop",
        "say_it_is_ai",
    } <= rule_ids
    assert {
        "steer_back",
        "use_catalog_figure",
        "hold_for_specialist",
        "refuse_secret",
        "soften_promise",
        "stop_the_pitch",
        "hand_off",
        "end_cleanly",
    } <= exit_ids
    for row in compliance["rules"]:
        assert row.get("exit", next(iter(exit_ids))) in exit_ids
    assert all("exit" not in row for row in compliance["safe_exits"])
    prompt = rules_and_exits_prompt()
    assert prompt.startswith("Rules, each with the safe exit")
    assert (
        "- Do not promise a credit limit, a sanctioned amount, or a limit range for this "
        "caller.\n  Safe exit: Say a specialist will confirm it"
    ) in prompt
    assert (
        "- If the caller says stop, not interested, or do not call, end the call. "
        "Do not add a last pitch.\n  Safe exit: Thank them and end the call."
    ) in prompt
    assert set(compliance["pii_never_collect"]) >= {
        "pan",
        "aadhaar",
        "full_card_number",
        "cvv",
        "otp",
    }
    assert compliance["prototype_label"] == PROTOTYPE_LABEL
    assert (ROOT / "data" / "catalog" / "SOURCES.md").stat().st_size > 0

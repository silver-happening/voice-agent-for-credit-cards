"""Scoring and the bake-off script. No network."""

from __future__ import annotations

import inspect

import pytest

from cardagent.bakeoff.corpus import LLM_TURNS, UTTERANCES, validate_corpus
from cardagent.bakeoff.findings import tts_module_mentions_timestamps
from cardagent.bakeoff.report import pending_section, render_section, replace_section
from cardagent.bakeoff.run import as_wav, repo_root
from cardagent.bakeoff.score import (
    corpus_number_recall,
    corpus_wer,
    extract_numbers,
    meets_stt_gate,
    number_hits,
    wer,
)


def test_corpus_matches_the_bakeoff_size() -> None:
    from cardagent.bakeoff.corpus import TTS_VOICES

    validate_corpus()
    assert sum(1 for item in UTTERANCES if item.language == "hinglish") == 40
    assert sum(1 for item in UTTERANCES if item.language == "english") == 20
    assert len(LLM_TURNS) == 20
    assert TTS_VOICES == ("simran_enhi_customer",)


def test_one_token_substitution_counts_as_one_edit() -> None:
    edits, tokens = wer("joining fee ₹500 है।", "Joining fee 500 hai")
    assert tokens == 4
    assert edits == 1


def test_identical_lines_have_zero_error() -> None:
    edits, tokens = wer("fee ₹1,000", "fee 1000")
    assert tokens == 2
    assert edits == 0


def test_number_recall_ignores_thousands_separators() -> None:
    hits, expected = number_hits(("30000", "3.75"), "spend 30,000 and interest 3.75%")
    assert (hits, expected) == (2, 2)
    assert extract_numbers("₹499 or ₹500") == ["499", "500"]


def test_micro_wer_and_gate() -> None:
    assert corpus_wer([("fee 500", "fee 500")]) == 0
    assert corpus_number_recall([(("500",), "500")]) == 1
    assert meets_stt_gate(0.15, 0.95) is True
    assert meets_stt_gate(0.16, 0.95) is False
    assert meets_stt_gate(None, 1.0) is False


def test_report_marks_a_synthetic_miss() -> None:
    section = render_section(
        {
            "hinglish_count": 40,
            "english_count": 20,
            "hinglish_wer": 0.2,
            "english_wer": 0.05,
            "number_count": 10,
            "number_recall": 0.9,
            "synthetic_gate": False,
            "tts_ttfb_s": {"simran_enhi_customer": 0.161},
            "llm_count": 20,
            "llm_ttft_s": 0.4,
            "tool_accuracy": 1.0,
            "stt_word_timestamps": True,
            "tts_word_timestamps": False,
        }
    )
    assert "synthetic round trip" in section
    assert "outside the synthetic bar" in section
    assert "20.0%" in section
    assert "0.161s" in section
    updated = replace_section("before\n" + pending_section() + "after\n", section)
    assert "outside the synthetic bar" in updated
    assert "Empty cells are not a pass." not in updated
    assert updated.startswith("before\n")
    assert updated.endswith("after\n")


def test_pending_section_does_not_claim_a_pass() -> None:
    text = pending_section()
    assert "not measured" in text
    assert "Empty cells are not a pass." in text


def test_wav_wrapper_and_repo_root() -> None:
    wav = as_wav(b"\x00\x00" * 8)
    assert wav.startswith(b"RIFF")
    assert as_wav(b"RIFF....") == b"RIFF...."
    assert (repo_root() / "Makefile").is_file()


def test_installed_sarvam_tts_has_no_word_timestamps() -> None:
    assert tts_module_mentions_timestamps() is False


def test_errors_hide_the_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    from cardagent.bakeoff.run import _public_error

    monkeypatch.setenv("SARVAM_API_KEY", "super-secret-value")
    text = _public_error(RuntimeError("super-secret-value was rejected"))
    assert "super-secret-value" not in text
    assert "[redacted]" in text


def test_runner_refuses_to_score_without_a_key(monkeypatch: pytest.MonkeyPatch) -> None:
    from cardagent.bakeoff.run import main

    monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    assert main() == 2


def test_runner_does_not_print_a_secret(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from cardagent.bakeoff.run import main

    source = inspect.getsource(main)
    assert "print(key" not in source
    assert "print(api_key" not in source
    monkeypatch.setenv("SARVAM_API_KEY", "")
    assert main() == 2
    captured = capsys.readouterr()
    assert "not set" in captured.err

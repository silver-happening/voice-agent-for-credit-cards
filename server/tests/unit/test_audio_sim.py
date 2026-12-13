"""Audio practice calls do not invent a reply time."""

from __future__ import annotations

from dataclasses import fields
from typing import get_args, get_origin, get_type_hints

import pytest

from cardagent.sim.audio_sim import REASON, AudioPractice, main, run_audio_practice


def _annotation_contains_float(annotation: object) -> bool:
    if annotation is float:
        return True
    origin = get_origin(annotation)
    if origin is None:
        return False
    return any(_annotation_contains_float(arg) for arg in get_args(annotation))


def test_run_audio_practice_was_not_measured() -> None:
    result = run_audio_practice()

    assert result.measured is False
    assert result.reason == "Reply time was not measured on a live call."
    assert result.reason == REASON


def test_audio_practice_has_no_float_field() -> None:
    result = run_audio_practice()
    hints = get_type_hints(AudioPractice)

    assert hints
    for field in fields(AudioPractice):
        assert not _annotation_contains_float(hints[field.name])
        assert not isinstance(getattr(result, field.name), float)


def test_main_skips_instead_of_failing(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    assert main(None) == 0

    captured = capsys.readouterr()
    assert captured.out == f"{REASON}\n{REASON}\n"
    assert captured.err == ""

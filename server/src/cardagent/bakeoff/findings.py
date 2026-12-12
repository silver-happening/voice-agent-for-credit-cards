"""Checks that do not need a provider API key."""

from __future__ import annotations

import inspect


def tts_module_mentions_timestamps() -> bool:
    """True when the installed Pipecat Sarvam TTS module mentions timestamps.

    Pipecat 1.18's Sarvam speech service emits audio frames only. Barge-in
    truncation therefore stays at sentence length.
    """
    from pipecat.services.sarvam import tts as sarvam_tts

    return "timestamp" in inspect.getsource(sarvam_tts).lower()

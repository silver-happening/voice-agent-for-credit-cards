"""STT, LLM, and TTS factories. Secrets stay out of ``describe_providers``."""

from __future__ import annotations

from typing import Any

from cardagent.config import Settings
from cardagent.providers.llm import FallbackLLM, build_llm
from cardagent.providers.stt import build_stt, stt_language_for, stt_mode_for, stt_model_for
from cardagent.providers.tts import build_tts, tts_model_for

__all__ = [
    "FallbackLLM",
    "build_llm",
    "build_stt",
    "build_tts",
    "describe_providers",
]


def describe_providers(settings: Settings) -> dict[str, Any]:
    """Provider choices recorded on a call. API keys are not included."""
    fallback_provider = settings.llm_fallback_provider
    return {
        "stt": {
            "provider": settings.stt_provider,
            "model": stt_model_for(settings),
            "language": stt_language_for(settings),
            "mode": stt_mode_for(settings),
        },
        "llm": {
            "provider": settings.llm_provider,
            "model": settings.llm_model,
            "temperature": settings.llm_temperature,
            "max_tokens": settings.llm_max_tokens,
            "fallback_provider": fallback_provider,
            "fallback_model": settings.llm_fallback_model if fallback_provider else None,
        },
        "tts": {
            "provider": settings.tts_provider,
            "model": tts_model_for(settings),
            "voice_id": settings.tts_voice_id,
            "language": settings.tts_language,
        },
    }

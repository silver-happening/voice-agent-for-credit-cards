"""Settings validation for the provider factory."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from cardagent.config import CallSettings, ProviderConfigError, Settings
from cardagent.providers import describe_providers
from cardagent.providers.stt import build_stt


def make_settings(**overrides: object) -> Settings:
    data: dict[str, object] = {"sarvam_api_key": "test-sarvam-key"}
    data.update(overrides)
    return Settings(**data)  # type: ignore[arg-type]


def test_open_calls_are_not_capped(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MAX_CONCURRENT_CALLS", raising=False)
    assert CallSettings().max_concurrent_calls == 0


def test_defaults_are_sarvam() -> None:
    settings = make_settings()
    assert settings.stt_provider == "sarvam"
    assert settings.stt_model == "saaras:v4"
    assert settings.stt_mode == "codemix"
    assert settings.stt_language == "hi-IN"
    assert settings.llm_provider == "sarvam"
    assert settings.llm_model == "sarvam-105b-conversations"
    assert settings.llm_temperature == 0.3
    assert settings.llm_max_tokens == 160
    assert settings.tts_provider == "sarvam"
    assert settings.tts_model == "bulbul:v4-flash"
    assert settings.tts_voice_id == "simran_enhi_customer"
    assert settings.tts_language == "hi-IN"


def test_missing_sarvam_key_fails_fast() -> None:
    with pytest.raises(ValidationError, match="SARVAM_API_KEY"):
        Settings()


def test_missing_deepgram_key_fails_fast() -> None:
    with pytest.raises(ValidationError, match="DEEPGRAM_API_KEY"):
        make_settings(stt_provider="deepgram")


def test_missing_azure_speech_settings_fail_fast() -> None:
    with pytest.raises(ValidationError, match="AZURE_SPEECH_KEY") as exc_info:
        make_settings(stt_provider="azure")
    assert "AZURE_SPEECH_REGION" in str(exc_info.value)


def test_openai_compatible_requires_base_url() -> None:
    with pytest.raises(ValidationError, match="LLM_BASE_URL"):
        make_settings(
            llm_provider="openai_compatible",
            llm_api_key="test-llm-key",
            llm_model="sarvam-30b",
        )


def test_azure_llm_requires_base_url() -> None:
    with pytest.raises(ValidationError, match="LLM_BASE_URL"):
        make_settings(llm_provider="azure", llm_api_key="test-llm-key", llm_model="gpt-4.1")


def test_non_sarvam_llm_requires_its_own_key() -> None:
    with pytest.raises(ValidationError, match="LLM_API_KEY"):
        make_settings(llm_provider="anthropic", llm_model="claude-sonnet-4-6")


def test_env_vars_select_the_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STT_PROVIDER", "deepgram")
    monkeypatch.setenv("DEEPGRAM_API_KEY", "dg-test")
    monkeypatch.setenv("SARVAM_API_KEY", "sarvam-test")
    monkeypatch.setenv("TTS_PROVIDER", "cartesia")
    monkeypatch.setenv("CARTESIA_API_KEY", "cartesia-test")
    monkeypatch.setenv("TTS_VOICE_ID", "voice-1")
    monkeypatch.setenv("LLM_TEMPERATURE", "0.6")

    settings = Settings()

    assert settings.stt_provider == "deepgram"
    assert settings.deepgram_api_key == "dg-test"
    assert settings.tts_provider == "cartesia"
    assert settings.tts_voice_id == "voice-1"
    assert settings.llm_temperature == 0.6
    assert settings.resolved_llm_api_key() == "sarvam-test"


def test_llm_api_key_overrides_sarvam_key() -> None:
    settings = make_settings(llm_api_key="explicit-llm-key")
    assert settings.resolved_llm_api_key() == "explicit-llm-key"


def test_factory_missing_key_fails_before_building() -> None:
    settings = Settings.model_construct(
        stt_provider="deepgram",
        stt_model="nova-3",
        stt_language="multi",
        deepgram_api_key=None,
    )
    with pytest.raises(ProviderConfigError, match="DEEPGRAM_API_KEY"):
        build_stt(settings)


def test_describe_providers_omits_secrets() -> None:
    settings = make_settings(
        llm_fallback_provider="groq",
        llm_fallback_model="llama-3.3-70b-versatile",
        llm_fallback_api_key="fallback-secret",
    )
    described = describe_providers(settings)
    blob = str(described)
    assert "test-sarvam-key" not in blob
    assert "fallback-secret" not in blob
    assert described == {
        "stt": {
            "provider": "sarvam",
            "model": "saaras:v4",
            "language": "hi-IN",
            "mode": "codemix",
        },
        "llm": {
            "provider": "sarvam",
            "model": "sarvam-105b-conversations",
            "temperature": 0.3,
            "max_tokens": 160,
            "fallback_provider": "groq",
            "fallback_model": "llama-3.3-70b-versatile",
        },
        "tts": {
            "provider": "sarvam",
            "model": "bulbul:v4-flash",
            "voice_id": "simran_enhi_customer",
            "language": "hi-IN",
        },
    }

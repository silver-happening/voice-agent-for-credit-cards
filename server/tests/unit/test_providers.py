"""Each provider value builds the matching Pipecat class. Constructors are mocked."""

from __future__ import annotations

from typing import Any

import pytest

from cardagent.config import Settings
from cardagent.providers import FallbackLLM, build_llm, build_stt, build_tts, describe_providers


def make_settings(**overrides: object) -> Settings:
    data: dict[str, object] = {"sarvam_api_key": "test-sarvam-key"}
    data.update(overrides)
    return Settings(**data)  # type: ignore[arg-type]


def _capture_init(monkeypatch: pytest.MonkeyPatch, cls: type) -> dict[str, Any]:
    captured: dict[str, Any] = {}

    def fake_init(self: Any, **kwargs: Any) -> None:
        captured.clear()
        captured.update(kwargs)

    monkeypatch.setattr(cls, "__init__", fake_init)
    return captured


def test_sarvam_stt_uses_settings_object(monkeypatch: pytest.MonkeyPatch) -> None:
    from pipecat.services.sarvam.stt import SarvamSTTService

    captured = _capture_init(monkeypatch, SarvamSTTService)
    service = build_stt(make_settings())

    assert isinstance(service, SarvamSTTService)
    assert set(captured) == {"api_key", "mode", "settings"}
    assert captured["api_key"] == "test-sarvam-key"
    assert captured["mode"] == "codemix"
    assert captured["settings"].model == "saaras:v4"
    assert captured["settings"].language == "hi-IN"


def test_sarvam_realtime_puts_mode_on_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    from pipecat.services.sarvam.stt import SarvamRealtimeSTTService

    captured = _capture_init(monkeypatch, SarvamRealtimeSTTService)
    service = build_stt(make_settings(stt_provider="sarvam_realtime"))

    assert isinstance(service, SarvamRealtimeSTTService)
    assert set(captured) == {"api_key", "endpointing", "settings"}
    assert captured["endpointing"] == "vad"
    assert captured["settings"].model == "saaras:v4"
    assert captured["settings"].language == "hi-IN"
    assert captured["settings"].mode == "codemix"
    assert "mode" not in captured


def test_deepgram_stt_defaults_and_override(monkeypatch: pytest.MonkeyPatch) -> None:
    from pipecat.services.deepgram.stt import DeepgramSTTService

    captured = _capture_init(monkeypatch, DeepgramSTTService)
    defaulted = build_stt(make_settings(stt_provider="deepgram", deepgram_api_key="dg-test"))
    assert isinstance(defaulted, DeepgramSTTService)
    assert captured["api_key"] == "dg-test"
    assert captured["settings"].model == "nova-3"
    assert captured["settings"].language == "multi"
    assert captured["settings"].interim_results is True
    assert "model" not in captured

    build_stt(
        make_settings(
            stt_provider="deepgram",
            deepgram_api_key="dg-test",
            stt_model="nova-2",
            stt_language="en",
        )
    )
    assert captured["settings"].model == "nova-2"
    assert captured["settings"].language == "en"


def test_azure_stt_auto_detects_hindi_and_english(monkeypatch: pytest.MonkeyPatch) -> None:
    from pipecat.services.azure.stt import AzureSTTService

    captured = _capture_init(monkeypatch, AzureSTTService)
    service = build_stt(
        make_settings(
            stt_provider="azure",
            azure_speech_key="azure-test",
            azure_speech_region="centralindia",
        )
    )

    assert isinstance(service, AzureSTTService)
    assert type(service).candidate_languages == ("hi-IN", "en-IN")
    assert captured["api_key"] == "azure-test"
    assert captured["region"] == "centralindia"
    assert captured["settings"].language == "hi-IN"
    assert "language" not in captured


def test_sarvam_llm_settings_and_shared_key(monkeypatch: pytest.MonkeyPatch) -> None:
    from pipecat.services.sarvam.llm import SarvamLLMService

    captured = _capture_init(monkeypatch, SarvamLLMService)
    service = build_llm(make_settings(llm_temperature=0.4, llm_max_tokens=120))

    assert isinstance(service, SarvamLLMService)
    assert captured["api_key"] == "test-sarvam-key"
    assert captured["run_in_parallel"] is False
    assert captured["settings"].model == "sarvam-105b-conversations"
    assert captured["settings"].temperature == 0.4
    assert captured["settings"].max_tokens == 120
    assert captured["settings"].extra["parallel_tool_calls"] is False
    assert "model" not in captured


def test_llm_api_key_is_passed_when_set(monkeypatch: pytest.MonkeyPatch) -> None:
    from pipecat.services.sarvam.llm import SarvamLLMService

    captured = _capture_init(monkeypatch, SarvamLLMService)
    build_llm(make_settings(llm_api_key="explicit-llm-key"))
    assert captured["api_key"] == "explicit-llm-key"


@pytest.mark.parametrize(
    ("provider", "model", "cls_path"),
    [
        ("openai", "gpt-4.1", "pipecat.services.openai.llm.OpenAILLMService"),
        ("anthropic", "claude-sonnet-4-6", "pipecat.services.anthropic.llm.AnthropicLLMService"),
        ("google", "gemini-2.5-flash", "pipecat.services.google.llm.GoogleLLMService"),
        ("groq", "llama-3.3-70b-versatile", "pipecat.services.groq.llm.GroqLLMService"),
    ],
)
def test_llm_provider_builds_its_class(
    monkeypatch: pytest.MonkeyPatch,
    provider: str,
    model: str,
    cls_path: str,
) -> None:
    module_name, class_name = cls_path.rsplit(".", 1)
    module = __import__(module_name, fromlist=[class_name])
    cls = getattr(module, class_name)
    captured = _capture_init(monkeypatch, cls)

    service = build_llm(
        make_settings(llm_provider=provider, llm_model=model, llm_api_key="provider-key")
    )

    assert isinstance(service, cls)
    assert captured["api_key"] == "provider-key"
    assert captured["settings"].model == model
    assert captured["settings"].temperature == 0.3
    assert captured["settings"].max_tokens == 160
    assert "model" not in captured
    if provider == "anthropic":
        assert captured["settings"].enable_prompt_caching is True


def test_openai_compatible_passes_base_url(monkeypatch: pytest.MonkeyPatch) -> None:
    from pipecat.services.openai.llm import OpenAILLMService

    captured = _capture_init(monkeypatch, OpenAILLMService)
    service = build_llm(
        make_settings(
            llm_provider="openai_compatible",
            llm_model="sarvam-30b",
            llm_api_key="vllm-key",
            llm_base_url="http://gpu.internal/v1",
        )
    )

    assert isinstance(service, OpenAILLMService)
    assert captured["base_url"] == "http://gpu.internal/v1"
    assert captured["settings"].model == "sarvam-30b"


def test_azure_llm_uses_base_url_as_endpoint(monkeypatch: pytest.MonkeyPatch) -> None:
    from pipecat.services.azure.llm import AzureLLMService

    captured = _capture_init(monkeypatch, AzureLLMService)
    service = build_llm(
        make_settings(
            llm_provider="azure",
            llm_model="gpt-4.1",
            llm_api_key="azure-llm-key",
            llm_base_url="https://example.openai.azure.com/openai/v1",
        )
    )

    assert isinstance(service, AzureLLMService)
    assert captured["endpoint"] == "https://example.openai.azure.com/openai/v1"
    assert captured["api_key"] == "azure-llm-key"
    assert captured["settings"].model == "gpt-4.1"


def test_fallback_flag_wraps_primary_and_backup(monkeypatch: pytest.MonkeyPatch) -> None:
    from pipecat.services.openai.llm import OpenAILLMService
    from pipecat.services.sarvam.llm import SarvamLLMService

    primary_captured = _capture_init(monkeypatch, SarvamLLMService)
    fallback_captured = _capture_init(monkeypatch, OpenAILLMService)
    settings = make_settings(
        llm_fallback_provider="openai",
        llm_fallback_model="gpt-4.1",
        llm_fallback_api_key="fallback-key",
    )

    wrapped = build_llm(settings)
    raw = build_llm(settings, fallback=False)

    assert isinstance(wrapped, FallbackLLM)
    assert isinstance(wrapped.primary, SarvamLLMService)
    assert isinstance(wrapped.fallback, OpenAILLMService)
    assert primary_captured["api_key"] == "test-sarvam-key"
    assert fallback_captured["api_key"] == "fallback-key"
    assert isinstance(raw, SarvamLLMService)


def test_sarvam_tts_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    from pipecat.services.sarvam.tts import SarvamTTSService

    captured = _capture_init(monkeypatch, SarvamTTSService)
    service = build_tts(make_settings())

    assert isinstance(service, SarvamTTSService)
    assert set(captured) == {"api_key", "sample_rate", "settings", "text_aggregation_mode"}
    assert captured["text_aggregation_mode"].value == "token"
    assert captured["sample_rate"] == 24000
    assert captured["settings"].model == "bulbul:v4-flash"
    assert captured["settings"].voice == "simran_enhi_customer"
    assert captured["settings"].language == "hi-IN"
    assert captured["settings"].min_buffer_size == 30
    assert "voice" not in captured
    assert "language" not in captured


def test_cartesia_and_elevenlabs_tts(monkeypatch: pytest.MonkeyPatch) -> None:
    from pipecat.services.cartesia.tts import CartesiaTTSService
    from pipecat.services.elevenlabs.tts import ElevenLabsTTSService

    cartesia = _capture_init(monkeypatch, CartesiaTTSService)
    cartesia_service = build_tts(
        make_settings(
            tts_provider="cartesia",
            cartesia_api_key="cartesia-test",
            tts_voice_id="sonic-voice",
        )
    )
    assert isinstance(cartesia_service, CartesiaTTSService)
    assert cartesia["api_key"] == "cartesia-test"
    assert cartesia["settings"].model == "sonic-3.6"
    assert cartesia["settings"].voice == "sonic-voice"
    assert cartesia["settings"].language == "hi-IN"

    eleven = _capture_init(monkeypatch, ElevenLabsTTSService)
    eleven_service = build_tts(
        make_settings(
            tts_provider="elevenlabs",
            elevenlabs_api_key="eleven-test",
            tts_voice_id="eleven-voice",
            tts_model="eleven_turbo_v2_5",
        )
    )
    assert isinstance(eleven_service, ElevenLabsTTSService)
    assert eleven["settings"].model == "eleven_turbo_v2_5"
    assert eleven["settings"].voice == "eleven-voice"

    described = describe_providers(
        make_settings(tts_provider="elevenlabs", elevenlabs_api_key="eleven-test")
    )
    assert described["tts"]["model"] == "eleven_flash_v2_5"

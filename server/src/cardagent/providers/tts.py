"""Build a Pipecat TTS service from settings.

Voice, model, language, and Sarvam's ``min_buffer_size`` go on the service
``Settings`` object. Pipecat 1.18 ignores ``voice`` and ``language`` passed as
bare constructor arguments.
"""

from __future__ import annotations

from typing import Any

from cardagent.config import Settings

SARVAM_TTS_MODEL = "bulbul:v4-flash"
SARVAM_TTS_SAMPLE_RATE = 24000
SARVAM_MIN_BUFFER_SIZE = 30
CARTESIA_MODEL = "sonic-3.6"
ELEVENLABS_FLASH_MODEL = "eleven_flash_v2_5"


def tts_model_for(settings: Settings) -> str:
    """Model id actually handed to the selected TTS service."""
    model = settings.tts_model
    if settings.tts_provider == "cartesia" and model.startswith("bulbul:"):
        return CARTESIA_MODEL
    if settings.tts_provider == "elevenlabs" and model.startswith("bulbul:"):
        return ELEVENLABS_FLASH_MODEL
    return model


def build_tts(settings: Settings) -> Any:
    """Return the Pipecat TTS service selected by ``TTS_PROVIDER``."""
    settings.ensure_tts()
    provider = settings.tts_provider
    if provider == "sarvam":
        return _build_sarvam(settings)
    if provider == "cartesia":
        return _build_cartesia(settings)
    if provider == "elevenlabs":
        return _build_elevenlabs(settings)
    raise ValueError(f"Unsupported TTS_PROVIDER {provider!r}")


def _voice_settings(settings_cls: type, settings: Settings) -> Any:
    return settings_cls(
        model=tts_model_for(settings),
        voice=settings.tts_voice_id,
        language=settings.tts_language,
    )


def _build_sarvam(settings: Settings) -> Any:
    from pipecat.services.sarvam.tts import SarvamTTSService
    from pipecat.services.tts_service import TextAggregationMode

    return SarvamTTSService(
        api_key=settings.resolved_tts_api_key(),
        sample_rate=SARVAM_TTS_SAMPLE_RATE,
        # The sentence guard already cuts the text into checked pieces. Voice
        # aggregation would hold its first words until the sentence ends.
        text_aggregation_mode=TextAggregationMode.TOKEN,
        settings=SarvamTTSService.Settings(
            model=tts_model_for(settings),
            voice=settings.tts_voice_id,
            language=settings.tts_language,
            min_buffer_size=SARVAM_MIN_BUFFER_SIZE,
        ),
    )


def _build_cartesia(settings: Settings) -> Any:
    from pipecat.services.cartesia.tts import CartesiaTTSService

    return CartesiaTTSService(
        api_key=settings.resolved_tts_api_key(),
        settings=_voice_settings(CartesiaTTSService.Settings, settings),
    )


def _build_elevenlabs(settings: Settings) -> Any:
    from pipecat.services.elevenlabs.tts import ElevenLabsTTSService

    return ElevenLabsTTSService(
        api_key=settings.resolved_tts_api_key(),
        settings=_voice_settings(ElevenLabsTTSService.Settings, settings),
    )

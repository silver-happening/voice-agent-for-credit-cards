"""Build a Pipecat STT service from settings.

Model, language, and interim-result options go on the service ``Settings``
object. ``mode`` stays a constructor argument for ``SarvamSTTService`` because
that is where Pipecat 1.18 reads it. ``SarvamRealtimeSTTService`` rejects
``mode`` as a constructor argument, so it is a setting there.
"""

from __future__ import annotations

from typing import Any

from cardagent.config import Settings

SARVAM_STT_MODEL = "saaras:v4"
DEEPGRAM_MODEL = "nova-3"
DEEPGRAM_LANGUAGE = "multi"
AZURE_CANDIDATE_LANGUAGES = ("hi-IN", "en-IN")

_azure_cls: Any = None


def stt_model_for(settings: Settings) -> str:
    """Model id actually handed to the selected STT service."""
    if settings.stt_provider == "deepgram" and settings.stt_model.startswith("saaras:"):
        return DEEPGRAM_MODEL
    return settings.stt_model


def stt_language_for(settings: Settings) -> str:
    """Language id actually handed to the selected STT service."""
    if settings.stt_provider == "deepgram" and settings.stt_language == "hi-IN":
        return DEEPGRAM_LANGUAGE
    return settings.stt_language


def stt_mode_for(settings: Settings) -> str | None:
    if settings.stt_provider in {"sarvam", "sarvam_realtime"}:
        return settings.stt_mode
    return None


def build_stt(settings: Settings) -> Any:
    """Return the Pipecat STT service selected by ``STT_PROVIDER``."""
    settings.ensure_stt()
    provider = settings.stt_provider
    if provider == "sarvam":
        return _build_sarvam(settings)
    if provider == "sarvam_realtime":
        return _build_sarvam_realtime(settings)
    if provider == "deepgram":
        return _build_deepgram(settings)
    if provider == "azure":
        return _build_azure(settings)
    raise ValueError(f"Unsupported STT_PROVIDER {provider!r}")


def _build_sarvam(settings: Settings) -> Any:
    from pipecat.services.sarvam.stt import SarvamSTTService

    return SarvamSTTService(
        api_key=settings.resolved_stt_api_key(),
        mode=settings.stt_mode,
        settings=SarvamSTTService.Settings(
            model=stt_model_for(settings),
            language=stt_language_for(settings),
        ),
    )


def _build_sarvam_realtime(settings: Settings) -> Any:
    from pipecat.services.sarvam.stt import SarvamRealtimeSTTService

    # ``endpointing="vad"`` is Sarvam's server-side end of turn. ``mode`` is a
    # setting on this class; a constructor kwarg raises TypeError in 1.18.
    return SarvamRealtimeSTTService(
        api_key=settings.resolved_stt_api_key(),
        endpointing="vad",
        settings=SarvamRealtimeSTTService.Settings(
            model=stt_model_for(settings),
            language=stt_language_for(settings),
            mode=settings.stt_mode,
        ),
    )


def _build_deepgram(settings: Settings) -> Any:
    from pipecat.services.deepgram.stt import DeepgramSTTService

    return DeepgramSTTService(
        api_key=settings.resolved_stt_api_key(),
        settings=DeepgramSTTService.Settings(
            model=stt_model_for(settings),
            language=stt_language_for(settings),
            interim_results=True,
        ),
    )


def _build_azure(settings: Settings) -> Any:
    from pipecat.services.azure.stt import AzureSTTService

    region = (settings.azure_speech_region or "").strip()
    service_cls = azure_hinglish_stt_service()
    return service_cls(
        api_key=settings.resolved_stt_api_key(),
        region=region,
        settings=AzureSTTService.Settings(
            language=stt_language_for(settings),
        ),
    )


def azure_hinglish_stt_service() -> Any:
    """``AzureSTTService`` subclass that auto-detects Hindi and English.

    Pipecat 1.18 ``AzureSTTService`` stores one recognition language.
    Continuous recognition is rebuilt with Azure's
    ``AutoDetectSourceLanguageConfig`` so a Hinglish caller can land in
    ``hi-IN`` or ``en-IN``.
    """
    global _azure_cls
    if _azure_cls is not None:
        return _azure_cls

    from pipecat.services.azure.stt import AzureSTTService

    class AzureHinglishSTTService(AzureSTTService):
        candidate_languages = AZURE_CANDIDATE_LANGUAGES

        async def _connect(self) -> None:
            if self._audio_stream:
                return

            try:
                from azure.cognitiveservices.speech import (  # type: ignore[import-untyped]
                    PropertyId,
                    SpeechRecognizer,
                )
                from azure.cognitiveservices.speech.audio import (  # type: ignore[import-untyped]
                    AudioStreamFormat,
                    PushAudioInputStream,
                )
                from azure.cognitiveservices.speech.dialog import (  # type: ignore[import-untyped]
                    AudioConfig,
                )
                from azure.cognitiveservices.speech.languageconfig import (  # type: ignore[import-untyped]
                    AutoDetectSourceLanguageConfig,
                )

                stream_format = AudioStreamFormat(samples_per_second=self.sample_rate, channels=1)
                self._audio_stream = PushAudioInputStream(stream_format)
                audio_config = AudioConfig(stream=self._audio_stream)
                # A single SpeechConfig language conflicts with auto-detect.
                self._speech_config.set_property(
                    PropertyId.SpeechServiceConnection_RecoLanguage,
                    "",
                )
                auto_detect = AutoDetectSourceLanguageConfig(
                    languages=list(self.candidate_languages)
                )
                recognizer = SpeechRecognizer(
                    speech_config=self._speech_config,
                    audio_config=audio_config,
                    auto_detect_source_language_config=auto_detect,
                )
                self._speech_recognizer = recognizer
                recognizer.recognizing.connect(self._on_handle_recognizing)
                recognizer.recognized.connect(self._on_handle_recognized)
                recognizer.canceled.connect(self._on_handle_canceled)
                recognizer.start_continuous_recognition_async()
            except Exception as exc:
                await self.push_error(
                    error_msg=f"Uncaught exception during initialization: {exc}",
                    exception=exc,
                )

    _azure_cls = AzureHinglishSTTService
    return _azure_cls

"""Typed configuration.

``CallSettings`` loads the session and pipeline variables and does not require
provider keys, so the health check and ICE route can start without them.
``Settings`` adds the STT, LLM, and TTS factory variables. The selected
provider must have its key, and ``openai_compatible`` (and Azure OpenAI) must
have a base URL.
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

STTProvider = Literal["sarvam", "sarvam_realtime", "deepgram", "azure"]
LLMProvider = Literal[
    "sarvam",
    "openai",
    "anthropic",
    "google",
    "groq",
    "azure",
    "openai_compatible",
]
TTSProvider = Literal["sarvam", "cartesia", "elevenlabs"]
SarvamMode = Literal["transcribe", "translate", "verbatim", "translit", "codemix"]

_URL_REQUIRED_LLM = frozenset({"openai_compatible", "azure"})


class ProviderConfigError(ValueError):
    """The selected provider is missing a key or another required setting."""


def _blank(value: str | None) -> bool:
    return value is None or not str(value).strip()


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = str(value).strip()
    return stripped or None


TransportName = Literal["smallwebrtc", "daily", "livekit"]
TurnMode = Literal["smart_turn", "vad"]

DEFAULT_ICE_SERVERS_JSON = '[{"urls":"stun:stun.l.google.com:19302"}]'
DEFAULT_IP_HASH_SALT = "dhwani-dev"
# Silence before the idle prompt is half of IDLE_TIMEOUT_SECS (15s when the timeout is 30s).
IDLE_PROMPT_FRACTION = 0.5
# Polite wrap-up starts this many seconds before MAX_CALL_SECONDS.
WRAP_UP_BEFORE_LIMIT_SECS = 30


class CallSettings(BaseSettings):
    """Session, ICE, and call-lifecycle settings. Provider keys are not required."""

    model_config = SettingsConfigDict(
        env_file=None,
        extra="ignore",
        case_sensitive=False,
    )

    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000,http://[::1]:3000"
    transport: TransportName = "smallwebrtc"
    ice_servers_json: str = DEFAULT_ICE_SERVERS_JSON
    turn_url: str | None = None
    turn_username: str | None = None
    turn_credential: str | None = None
    turn_mode: TurnMode = "smart_turn"
    vad_stop_secs: float = Field(default=0.2, gt=0)
    # Only used when TURN_MODE=vad: how long the caller may stay quiet after the VAD sees
    # them stop before the turn ends. Raise it if Dhwani cuts in on thinking pauses.
    user_speech_timeout_secs: float = Field(default=1.2, gt=0)
    interrupt_min_words: int = Field(default=2, ge=1)
    max_call_seconds: int = Field(default=600, ge=1)
    idle_timeout_secs: int = Field(default=30, ge=1)
    # Kept so an old MAX_CONCURRENT_CALLS value does not crash startup. Not enforced.
    max_concurrent_calls: int = Field(default=0, ge=0)
    rate_limit_per_ip_per_hour: int = Field(default=0, ge=0)
    ip_hash_salt: str = DEFAULT_IP_HASH_SALT

    @field_validator("turn_url", "turn_username", "turn_credential", mode="before")
    @classmethod
    def _blank_turn_is_missing(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("cors_origins", "ice_servers_json", "ip_hash_salt", mode="before")
    @classmethod
    def _strip_session_text(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("ip_hash_salt", mode="after")
    @classmethod
    def _default_salt(cls, value: str) -> str:
        return value or DEFAULT_IP_HASH_SALT

    @field_validator("cors_origins", mode="after")
    @classmethod
    def _default_cors(cls, value: str) -> str:
        return value or "http://localhost:3000,http://127.0.0.1:3000,http://[::1]:3000"

    @field_validator("ice_servers_json", mode="after")
    @classmethod
    def _default_ice(cls, value: str) -> str:
        return value or DEFAULT_ICE_SERVERS_JSON


class Settings(CallSettings):
    """Environment-backed settings for ``build_stt``, ``build_llm``, and ``build_tts``.

    ``AZURE_SPEECH_KEY`` and ``AZURE_SPEECH_REGION`` are not in the section 4.2
    table. Pipecat's ``AzureSTTService`` requires both, so they are required
    when ``STT_PROVIDER=azure``. Azure OpenAI uses ``LLM_API_KEY`` plus
    ``LLM_BASE_URL`` as the endpoint.
    """

    stt_provider: STTProvider = "sarvam"
    stt_model: str = "saaras:v4"
    stt_mode: SarvamMode = "codemix"
    stt_language: str = "hi-IN"

    sarvam_api_key: str | None = None
    deepgram_api_key: str | None = None
    cartesia_api_key: str | None = None
    elevenlabs_api_key: str | None = None
    azure_speech_key: str | None = None
    azure_speech_region: str | None = None

    llm_provider: LLMProvider = "sarvam"
    llm_model: str = "sarvam-105b-conversations"
    llm_api_key: str | None = None
    llm_base_url: str | None = None
    llm_temperature: float = Field(
        default=0.3,
        ge=0.0,
        le=2.0,
        description="Sampling temperature. The voice agent runs between 0.3 and 0.6.",
    )
    llm_max_tokens: int = Field(default=160, ge=1)

    llm_fallback_provider: LLMProvider | None = None
    llm_fallback_model: str | None = None
    llm_fallback_api_key: str | None = None
    llm_fallback_base_url: str | None = None

    tts_provider: TTSProvider = "sarvam"
    tts_voice_id: str = "simran_enhi_customer"
    tts_model: str = "bulbul:v4-flash"
    tts_language: str = "hi-IN"

    @field_validator(
        "sarvam_api_key",
        "deepgram_api_key",
        "cartesia_api_key",
        "elevenlabs_api_key",
        "azure_speech_key",
        "azure_speech_region",
        "llm_api_key",
        "llm_base_url",
        "llm_fallback_provider",
        "llm_fallback_model",
        "llm_fallback_api_key",
        "llm_fallback_base_url",
        mode="before",
    )
    @classmethod
    def _empty_string_is_missing(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator(
        "stt_model",
        "stt_language",
        "llm_model",
        "tts_voice_id",
        "tts_model",
        "tts_language",
        mode="before",
    )
    @classmethod
    def _strip_required_text(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value

    @model_validator(mode="after")
    def _selected_providers_are_configured(self) -> Settings:
        problems = (
            self.stt_problems()
            + self.llm_problems()
            + self.tts_problems()
            + self.fallback_problems()
        )
        if problems:
            raise ValueError("; ".join(problems))
        return self

    def ensure_stt(self) -> None:
        self._raise_problems(self.stt_problems())

    def ensure_llm(self) -> None:
        self._raise_problems(self.llm_problems())

    def ensure_tts(self) -> None:
        self._raise_problems(self.tts_problems())

    def ensure_fallback(self) -> None:
        self._raise_problems(self.fallback_problems())

    def stt_problems(self) -> list[str]:
        problems: list[str] = []
        if self.stt_provider in {"sarvam", "sarvam_realtime"} and _blank(self.sarvam_api_key):
            problems.append(
                "SARVAM_API_KEY is required when STT_PROVIDER is sarvam or sarvam_realtime"
            )
        if self.stt_provider == "deepgram" and _blank(self.deepgram_api_key):
            problems.append("DEEPGRAM_API_KEY is required when STT_PROVIDER is deepgram")
        if self.stt_provider == "azure":
            if _blank(self.azure_speech_key):
                problems.append("AZURE_SPEECH_KEY is required when STT_PROVIDER is azure")
            if _blank(self.azure_speech_region):
                problems.append("AZURE_SPEECH_REGION is required when STT_PROVIDER is azure")
        return problems

    def llm_problems(self) -> list[str]:
        problems: list[str] = []
        if self.llm_provider == "sarvam":
            if _blank(self.llm_api_key) and _blank(self.sarvam_api_key):
                problems.append(
                    "SARVAM_API_KEY is required when LLM_PROVIDER is sarvam "
                    "(LLM_API_KEY overrides it)"
                )
        elif _blank(self.llm_api_key):
            problems.append(f"LLM_API_KEY is required when LLM_PROVIDER is {self.llm_provider}")
        if self.llm_provider in _URL_REQUIRED_LLM and _blank(self.llm_base_url):
            problems.append(f"LLM_BASE_URL is required when LLM_PROVIDER is {self.llm_provider}")
        return problems

    def tts_problems(self) -> list[str]:
        problems: list[str] = []
        if self.tts_provider == "sarvam" and _blank(self.sarvam_api_key):
            problems.append("SARVAM_API_KEY is required when TTS_PROVIDER is sarvam")
        if self.tts_provider == "cartesia" and _blank(self.cartesia_api_key):
            problems.append("CARTESIA_API_KEY is required when TTS_PROVIDER is cartesia")
        if self.tts_provider == "elevenlabs" and _blank(self.elevenlabs_api_key):
            problems.append("ELEVENLABS_API_KEY is required when TTS_PROVIDER is elevenlabs")
        return problems

    def fallback_problems(self) -> list[str]:
        provider = self.llm_fallback_provider
        if provider is None:
            return []
        problems: list[str] = []
        if _blank(self.llm_fallback_model):
            problems.append("LLM_FALLBACK_MODEL is required when LLM_FALLBACK_PROVIDER is set")
        if provider == "sarvam":
            if _blank(self.llm_fallback_api_key) and _blank(self.sarvam_api_key):
                problems.append(
                    "SARVAM_API_KEY is required when LLM_FALLBACK_PROVIDER is sarvam "
                    "(LLM_FALLBACK_API_KEY overrides it)"
                )
        elif _blank(self.llm_fallback_api_key):
            problems.append(
                f"LLM_FALLBACK_API_KEY is required when LLM_FALLBACK_PROVIDER is {provider}"
            )
        if provider in _URL_REQUIRED_LLM and _blank(self.llm_fallback_base_url):
            problems.append(
                f"LLM_FALLBACK_BASE_URL is required when LLM_FALLBACK_PROVIDER is {provider}"
            )
        return problems

    def resolved_llm_api_key(self) -> str:
        """Key passed to the primary LLM. Sarvam defaults to ``SARVAM_API_KEY``."""
        explicit = _clean(self.llm_api_key)
        if explicit:
            return explicit
        if self.llm_provider == "sarvam":
            shared = _clean(self.sarvam_api_key)
            if shared:
                return shared
        self._raise_problems(self.llm_problems())
        raise ProviderConfigError("LLM_API_KEY is required for the selected provider")

    def resolved_fallback_api_key(self) -> str:
        explicit = _clean(self.llm_fallback_api_key)
        if explicit:
            return explicit
        if self.llm_fallback_provider == "sarvam":
            shared = _clean(self.sarvam_api_key)
            if shared:
                return shared
        self._raise_problems(self.fallback_problems())
        raise ProviderConfigError("LLM_FALLBACK_API_KEY is required for the fallback provider")

    def resolved_stt_api_key(self) -> str:
        if self.stt_provider in {"sarvam", "sarvam_realtime"}:
            key = _clean(self.sarvam_api_key)
            env_name = "SARVAM_API_KEY"
        elif self.stt_provider == "deepgram":
            key = _clean(self.deepgram_api_key)
            env_name = "DEEPGRAM_API_KEY"
        else:
            key = _clean(self.azure_speech_key)
            env_name = "AZURE_SPEECH_KEY"
        if not key:
            raise ProviderConfigError(
                f"{env_name} is required when STT_PROVIDER is {self.stt_provider}"
            )
        return key

    def resolved_tts_api_key(self) -> str:
        if self.tts_provider == "sarvam":
            key = _clean(self.sarvam_api_key)
            env_name = "SARVAM_API_KEY"
        elif self.tts_provider == "cartesia":
            key = _clean(self.cartesia_api_key)
            env_name = "CARTESIA_API_KEY"
        else:
            key = _clean(self.elevenlabs_api_key)
            env_name = "ELEVENLABS_API_KEY"
        if not key:
            raise ProviderConfigError(
                f"{env_name} is required when TTS_PROVIDER is {self.tts_provider}"
            )
        return key

    @staticmethod
    def _raise_problems(problems: list[str]) -> None:
        if problems:
            raise ProviderConfigError("; ".join(problems))

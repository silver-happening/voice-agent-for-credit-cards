"""Build a Pipecat LLM service from settings, with a one-shot fallback.

``ServiceSwitcherStrategyFailover`` in Pipecat 1.18 only switches after a
service reports itself unusable. A 429, a connection error, and a slow first
token leave the service usable, so they never trip that strategy. ``FallbackLLM``
retries the configured fallback once for those cases.
"""

from __future__ import annotations

import asyncio
import inspect
import logging
from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Any, NoReturn, TypeVar

from cardagent.config import LLMProvider, Settings

logger = logging.getLogger("cardagent.providers")

FIRST_TOKEN_TIMEOUT_S = 3.0
_CONNECTION_ERROR_NAMES = frozenset(
    {
        "APIConnectionError",
        "ConnectError",
        "ConnectTimeout",
        "ClientConnectorError",
        "ClientConnectionError",
        "ConnectionClosedError",
    }
)

T = TypeVar("T")
Operation = Callable[[Any], T | Awaitable[T]]


class FirstTokenTimeout(TimeoutError):
    """The primary model produced no token within the first-token budget."""


class RetryableProviderError(Exception):
    """A provider failure that may be tried once on the fallback."""

    def __init__(self, original: BaseException):
        super().__init__(str(original))
        self.original = original


def status_code_of(exc: BaseException) -> int | None:
    for attr in ("status_code", "status"):
        value = getattr(exc, attr, None)
        if isinstance(value, int) and not isinstance(value, bool):
            return value
    response = getattr(exc, "response", None)
    if response is None:
        return None
    for attr in ("status_code", "status"):
        value = getattr(response, attr, None)
        if isinstance(value, int) and not isinstance(value, bool):
            return value
    return None


def is_quota_exhausted(exc: BaseException) -> bool:
    if status_code_of(exc) == 402:
        return True
    return "insufficient_quota" in str(exc).lower()


def is_retryable(exc: BaseException) -> bool:
    """Connection errors, HTTP 402, HTTP 429, and a late first token."""
    if isinstance(exc, (ConnectionError, TimeoutError, FirstTokenTimeout)):
        return True
    name = type(exc).__name__
    if name in _CONNECTION_ERROR_NAMES or "Connection" in name:
        return True
    code = status_code_of(exc)
    if code in (402, 429):
        return True
    return "insufficient_quota" in str(exc).lower()


def note_provider_failure(exc: BaseException, provider: str) -> None:
    """Log a Sarvam 402 as ``code=sarvam_credits_exhausted``."""
    if provider != "sarvam" or not is_quota_exhausted(exc):
        return
    logger.error(
        "Sarvam returned 402 insufficient_quota_error code=sarvam_credits_exhausted",
        extra={"code": "sarvam_credits_exhausted", "event": "error"},
    )


class FallbackLLM:
    """Try the primary LLM, then the fallback once, per call.

    A later call tries the primary again. The fallback itself is not retried.
    Streaming retries only when the failure happens before the first token.
    """

    def __init__(
        self,
        primary: Any,
        fallback: Any,
        *,
        primary_provider: str,
        fallback_provider: str,
        first_token_timeout_s: float = FIRST_TOKEN_TIMEOUT_S,
    ) -> None:
        self.primary = primary
        self.fallback = fallback
        self.primary_provider = primary_provider
        self.fallback_provider = fallback_provider
        self.first_token_timeout_s = first_token_timeout_s

    async def invoke(self, operation: Operation[T]) -> T:
        """Run ``operation(service)``. On a retryable failure, run it once more."""
        try:
            return await self._call(self.primary, self.primary_provider, operation, wrap=True)
        except RetryableProviderError:
            return await self._call(self.fallback, self.fallback_provider, operation, wrap=False)

    async def stream(self, operation: Operation[Any]) -> AsyncIterator[Any]:
        """Yield tokens from ``operation``. Retry once if none arrived in time."""
        try:
            async for token in self._tokens(
                self.primary, self.primary_provider, operation, wrap=True
            ):
                yield token
            return
        except RetryableProviderError:
            pass
        async for token in self._tokens(
            self.fallback, self.fallback_provider, operation, wrap=False
        ):
            yield token

    async def _call(
        self,
        service: Any,
        provider: str,
        operation: Operation[T],
        *,
        wrap: bool,
    ) -> T:
        try:
            result = operation(service)
            if inspect.isawaitable(result):
                result = await result
            return result
        except Exception as exc:
            self._fail(exc, provider, wrap=wrap)

    async def _tokens(
        self,
        service: Any,
        provider: str,
        operation: Operation[Any],
        *,
        wrap: bool,
    ) -> AsyncIterator[Any]:
        try:
            produced = operation(service)
            if inspect.isawaitable(produced):
                produced = await produced
            iterator = produced.__aiter__()
        except Exception as exc:
            self._fail(exc, provider, wrap=wrap)
            return

        try:
            first = await asyncio.wait_for(anext(iterator), self.first_token_timeout_s)
        except StopAsyncIteration:
            return
        except TimeoutError:
            await _aclose(iterator)
            self._fail(
                FirstTokenTimeout(f"first token exceeded {self.first_token_timeout_s}s"),
                provider,
                wrap=wrap,
            )
            return
        except Exception as exc:
            await _aclose(iterator)
            self._fail(exc, provider, wrap=wrap)
            return

        yield first
        try:
            async for item in iterator:
                yield item
        except Exception as exc:
            note_provider_failure(exc, provider)
            raise

    def _fail(self, exc: BaseException, provider: str, *, wrap: bool) -> NoReturn:
        note_provider_failure(exc, provider)
        if wrap and is_retryable(exc):
            raise RetryableProviderError(exc) from exc
        raise exc


def build_llm(settings: Settings, *, fallback: bool = True) -> Any:
    """Return the Pipecat LLM service selected by ``LLM_PROVIDER``.

    When ``fallback`` is true and ``LLM_FALLBACK_PROVIDER`` is set, the result
    is a ``FallbackLLM`` around the primary and fallback services.
    """
    settings.ensure_llm()
    primary = _build_llm_service(
        settings.llm_provider,
        model=settings.llm_model,
        api_key=settings.resolved_llm_api_key(),
        base_url=settings.llm_base_url,
        temperature=settings.llm_temperature,
        max_tokens=settings.llm_max_tokens,
    )
    if not fallback or settings.llm_fallback_provider is None:
        return primary
    settings.ensure_fallback()
    backup = _build_llm_service(
        settings.llm_fallback_provider,
        model=settings.llm_fallback_model or "",
        api_key=settings.resolved_fallback_api_key(),
        base_url=settings.llm_fallback_base_url,
        temperature=settings.llm_temperature,
        max_tokens=settings.llm_max_tokens,
    )
    return FallbackLLM(
        primary,
        backup,
        primary_provider=settings.llm_provider,
        fallback_provider=settings.llm_fallback_provider,
    )


def _build_llm_service(
    provider: LLMProvider,
    *,
    model: str,
    api_key: str,
    base_url: str | None,
    temperature: float,
    max_tokens: int,
) -> Any:
    if provider == "sarvam":
        from pipecat.services.sarvam.llm import SarvamLLMService

        return SarvamLLMService(
            api_key=api_key,
            run_in_parallel=False,
            settings=SarvamLLMService.Settings(
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                extra={"parallel_tool_calls": False},
            ),
        )
    if provider == "openai":
        from pipecat.services.openai.llm import OpenAILLMService

        return OpenAILLMService(
            api_key=api_key,
            settings=_sampling(OpenAILLMService.Settings, model, temperature, max_tokens),
        )
    if provider == "openai_compatible":
        from pipecat.services.openai.llm import OpenAILLMService

        if not base_url:
            raise ValueError("LLM_BASE_URL is required when LLM_PROVIDER is openai_compatible")
        return OpenAILLMService(
            api_key=api_key,
            base_url=base_url,
            settings=_sampling(OpenAILLMService.Settings, model, temperature, max_tokens),
        )
    if provider == "anthropic":
        from pipecat.services.anthropic.llm import AnthropicLLMService

        return AnthropicLLMService(
            api_key=api_key,
            settings=AnthropicLLMService.Settings(
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                enable_prompt_caching=True,
            ),
        )
    if provider == "google":
        from pipecat.services.google.llm import GoogleLLMService

        return GoogleLLMService(
            api_key=api_key,
            settings=_sampling(GoogleLLMService.Settings, model, temperature, max_tokens),
        )
    if provider == "groq":
        from pipecat.services.groq.llm import GroqLLMService

        return GroqLLMService(
            api_key=api_key,
            settings=_sampling(GroqLLMService.Settings, model, temperature, max_tokens),
        )
    if provider == "azure":
        from pipecat.services.azure.llm import AzureLLMService

        if not base_url:
            raise ValueError("LLM_BASE_URL is required when LLM_PROVIDER is azure")
        return AzureLLMService(
            api_key=api_key,
            endpoint=base_url,
            settings=_sampling(AzureLLMService.Settings, model, temperature, max_tokens),
        )
    raise ValueError(f"Unsupported LLM_PROVIDER {provider!r}")


def _sampling(settings_cls: type, model: str, temperature: float, max_tokens: int) -> Any:
    return settings_cls(model=model, temperature=temperature, max_tokens=max_tokens)


async def _aclose(iterator: Any) -> None:
    close = getattr(iterator, "aclose", None)
    if close is None:
        return
    try:
        await close()
    except (Exception, asyncio.CancelledError):
        logger.debug("failed to close LLM token stream", exc_info=True)

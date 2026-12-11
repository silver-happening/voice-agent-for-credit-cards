"""The LLM fallback retries once and does not call Sarvam."""

from __future__ import annotations

import asyncio
import logging

import pytest

from cardagent.providers.llm import FIRST_TOKEN_TIMEOUT_S, FallbackLLM


class StatusError(Exception):
    def __init__(self, status_code: int, message: str = "") -> None:
        super().__init__(message or f"http {status_code}")
        self.status_code = status_code


class Service:
    def __init__(self, name: str, fail: BaseException | None = None) -> None:
        self.name = name
        self.fail = fail
        self.calls = 0

    async def complete(self) -> str:
        self.calls += 1
        if self.fail is not None:
            raise self.fail
        return self.name


def _wrapper(
    primary: Service,
    fallback: Service,
    *,
    primary_provider: str = "sarvam",
    timeout: float = FIRST_TOKEN_TIMEOUT_S,
) -> FallbackLLM:
    return FallbackLLM(
        primary,
        fallback,
        primary_provider=primary_provider,
        fallback_provider="openai",
        first_token_timeout_s=timeout,
    )


def test_first_token_budget_is_three_seconds() -> None:
    assert FIRST_TOKEN_TIMEOUT_S == 3.0


async def test_retries_once_on_402_and_logs_sarvam_credits(
    caplog: pytest.LogCaptureFixture,
) -> None:
    primary = Service("primary", fail=StatusError(402, "insufficient_quota_error"))
    fallback = Service("fallback")
    wrapper = _wrapper(primary, fallback)

    with caplog.at_level(logging.ERROR, logger="cardagent.providers"):
        result = await wrapper.invoke(lambda service: service.complete())

    assert result == "fallback"
    assert primary.calls == 1
    assert fallback.calls == 1
    assert "code=sarvam_credits_exhausted" in caplog.text


async def test_retries_once_on_429_and_connection_error() -> None:
    for failure in (StatusError(429), ConnectionError("connection reset")):
        primary = Service("primary", fail=failure)
        fallback = Service("fallback")
        result = await _wrapper(primary, fallback).invoke(lambda service: service.complete())
        assert result == "fallback"
        assert primary.calls == 1
        assert fallback.calls == 1


async def test_fallback_failure_is_not_retried() -> None:
    primary = Service("primary", fail=StatusError(429))
    fallback = Service("fallback", fail=StatusError(429))

    with pytest.raises(StatusError):
        await _wrapper(primary, fallback).invoke(lambda service: service.complete())

    assert primary.calls == 1
    assert fallback.calls == 1


async def test_unrelated_error_does_not_call_fallback() -> None:
    primary = Service("primary", fail=StatusError(500))
    fallback = Service("fallback")

    with pytest.raises(StatusError):
        await _wrapper(primary, fallback).invoke(lambda service: service.complete())

    assert fallback.calls == 0


async def test_non_sarvam_402_retries_without_the_sarvam_code(
    caplog: pytest.LogCaptureFixture,
) -> None:
    primary = Service("primary", fail=StatusError(402, "insufficient_quota_error"))
    fallback = Service("fallback")
    wrapper = _wrapper(primary, fallback, primary_provider="openai")

    with caplog.at_level(logging.ERROR, logger="cardagent.providers"):
        result = await wrapper.invoke(lambda service: service.complete())

    assert result == "fallback"
    assert "sarvam_credits_exhausted" not in caplog.text


async def test_each_call_retries_once() -> None:
    primary = Service("primary", fail=StatusError(429))
    fallback = Service("fallback")
    wrapper = _wrapper(primary, fallback)

    assert await wrapper.invoke(lambda service: service.complete()) == "fallback"
    assert await wrapper.invoke(lambda service: service.complete()) == "fallback"
    assert primary.calls == 2
    assert fallback.calls == 2


async def test_slow_first_token_retries_once() -> None:
    primary = Service("primary")
    fallback = Service("fallback")

    async def operation(service: Service):
        service.calls += 1
        if service.name == "primary":
            await asyncio.sleep(1)
        yield service.name

    wrapper = _wrapper(primary, fallback, timeout=0.05)
    tokens = [token async for token in wrapper.stream(operation)]

    assert tokens == ["fallback"]
    assert primary.calls == 1
    assert fallback.calls == 1


async def test_fast_first_token_does_not_call_fallback() -> None:
    primary = Service("primary")
    fallback = Service("fallback")

    async def operation(service: Service):
        service.calls += 1
        yield service.name

    wrapper = _wrapper(primary, fallback, timeout=0.05)
    tokens = [token async for token in wrapper.stream(operation)]

    assert tokens == ["primary"]
    assert fallback.calls == 0

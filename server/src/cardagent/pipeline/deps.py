"""Injectable call dependencies. P1 fills every slot with a no-op stub.

RAG, guardrail processors, tools, and Postgres are later phases. A stub is not
a frame processor, so the pipeline leaves those stages out until a real
processor is supplied.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from cardagent.contracts.call_schema import Call
from cardagent.knowledge.catalog import Catalog, load_catalog
from cardagent.transport.signalling import CallStartParams


class StubRetriever:
    """No retrieval. ``processor`` stays unset so nothing is inserted."""

    processor: Any = None

    async def retrieve(self, query: str, **kwargs: object) -> None:
        return None


class StubGuards:
    """No input or output guard processors."""

    input_processor: Any = None
    output_processor: Any = None


class StubFlow:
    """No conversation flow. The system prompt is the catalog text."""

    def build(self, params: CallStartParams) -> None:
        return None


class StubTools:
    """No tool schemas. Side-effect tool names live on the interruption policy."""

    def schemas(self) -> None:
        return None


class StubMemory:
    """Keeps the finished ``Call`` in memory and does not open Postgres."""

    def __init__(self) -> None:
        self.calls: list[Call] = []

    async def load_customer(self, params: CallStartParams) -> None:
        return None

    async def finalise_call(self, call: Call) -> None:
        self.calls.append(call)


class StubTelemetry:
    """Records events on the object. No observer, no database."""

    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []
        self.observer: Any = None

    def emit(self, name: str, **payload: Any) -> None:
        self.events.append({"name": name, **payload})


@dataclass
class BotDeps:
    """What ``run_bot`` needs from the rest of the product.

    Any field may be a stub. P1 ships stubs for everything except the catalog.
    """

    catalog: Catalog
    retriever: Any = field(default_factory=StubRetriever)
    guards: Any = field(default_factory=StubGuards)
    flow_factory: Any = field(default_factory=StubFlow)
    tools: Any = field(default_factory=StubTools)
    memory: Any = field(default_factory=StubMemory)
    telemetry: Any = field(default_factory=StubTelemetry)
    # Optional frame processor that runs just before each model call.
    turn_hook: Any = None


def stub_deps(catalog: Catalog | None = None) -> BotDeps:
    """P1 dependencies: a real catalog and no-op everything else."""
    return BotDeps(catalog=catalog or load_catalog())

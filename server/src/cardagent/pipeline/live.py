"""What a live call uses: notes, search, saves, stages, timing, the sentence check, and a score.

Which card to pitch, eligibility wording, a sale versus a complaint, and when
to stop stay with Dhwani. Each sentence is checked before it is spoken.
A finished call records reply time, figure checks, and rule checks.
If Postgres or the search index is missing, the call still starts.
"""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import structlog
from pipecat.adapters.llm.schemas.function_schema import FunctionSchema
from pipecat.adapters.llm.schemas.tools_schema import ToolsSchema
from pipecat.frames.frames import EndFrame
from pipecat.processors.aggregators.llm_context import LLMContext, LLMContextMessage
from pipecat.services.llm_service import FunctionCallParams
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from cardagent.config import Settings
from cardagent.contracts.call_schema import (
    Call,
    EndReason,
    EvalStatus,
    Outcome,
    RecordingConsent,
    StageReached,
)
from cardagent.conversation.flow import (
    ShapeError,
    choose_card,
    initial_state,
    note_disclosure,
    record_answer,
    transition,
)
from cardagent.conversation.nodes import (
    DECISION_TOOLS,
    EDGES,
    STAGE_GUIDE,
    allowed_tools,
    next_question,
    task_message,
)
from cardagent.conversation.state import QUESTIONS, CallState
from cardagent.evals.outcome import final_outcome
from cardagent.evals.store import store_score
from cardagent.guardrails.output import SentenceGuard
from cardagent.knowledge.catalog import Catalog, load_catalog, repo_root
from cardagent.memory.context import CustomerContext, load_customer_context, to_prompt
from cardagent.memory.db import database_url, session_factory
from cardagent.memory.models import CallRow
from cardagent.memory.personas import apply_persona, get_persona, persona_context
from cardagent.memory.prompts import load_prompts
from cardagent.memory.repos import CallRepo, CustomerRepo
from cardagent.pipeline.builder import system_prompt
from cardagent.pipeline.deps import BotDeps, StubRetriever
from cardagent.pipeline.turn_hook import TurnHook
from cardagent.telemetry import TimingTelemetry
from cardagent.tools.cards import get_card_details, list_cards
from cardagent.tools.faqs import search_faqs
from cardagent.tools.handoff import forward_request, record_handoff
from cardagent.tools.recommend import match_cards, named_cards
from cardagent.tools.saves import (
    capture_lead,
    contains_secret,
    schedule_callback,
    set_consent,
    update_customer_profile,
)
from cardagent.transport.signalling import CallStartParams

logger = structlog.get_logger("cardagent.live")

MARKER = "\n\nCall so far:\n"
_QUESTION_FIELDS = frozenset(name for name, _prompt in QUESTIONS)
_STAGE_ORDER = list(StageReached)
_ENGINE: AsyncEngine | None = None
_RETRIEVERS: dict[str, Any] = {}
_NOTES_WARNED = False
_INDEX_WARNED = False

Factory = async_sessionmaker[AsyncSession]


def greeting_extra(
    *,
    open_case: str | None = None,
    offer: bool = False,
    last_summary: str | None = None,
) -> str | None:
    """One spoken sentence for a returning caller. Empty for a new caller."""
    if open_case:
        text = open_case.strip().rstrip(".")
        return f"I can see an open request: {text}."
    if offer:
        return "There is an offer on your record."
    if last_summary:
        short = " ".join(last_summary.split())
        if len(short) > 120:
            short = short[:120].rsplit(" ", 1)[0]
        short = short.rstrip(".")
        return f"Last time, {short}."
    return None


_DONE_LABELS = {
    "set_consent": "consent recorded",
    "capture_lead": "contact permission given and lead saved",
    "schedule_callback": "callback booked",
    "forward_request": "request passed to a specialist",
}


def _told_line(told: dict[str, Any]) -> str:
    """What the caller has said on this call, so the model sees it at once."""
    parts: list[str] = []
    for name, value in told.items():
        shown = ", ".join(str(item) for item in value) if isinstance(value, list) else str(value)
        parts.append(f"{name.replace('_', ' ')} {shown}")
    return f"Told on this call: {'; '.join(parts)}" if parts else ""


def default_index_dir() -> Path:
    raw = os.environ.get("INDEX_DIR", "").strip()
    if raw:
        return Path(raw)
    return repo_root() / "data" / "index"


class LiveCall:
    """One call's notes, stage, and tool handlers."""

    def __init__(
        self,
        catalog: Catalog,
        *,
        factory: Factory | None = None,
        use_database: bool = True,
    ) -> None:
        self.catalog = catalog
        self.state: CallState = initial_state()
        self.furthest = StageReached.greeting
        self.customer_id: str | None = None
        self.call_stored = False
        self._shown_question: str | None = None
        self.told: dict[str, Any] = {}
        # Things already done by a tool on this call, so the prompt can say not to redo them.
        self.done: list[str] = []
        # Cards move_stage may pick: ranked by recommend_cards, named by the caller, or
        # the offer already on their record. The card in view is always allowed too.
        self.ranked: set[str] = set()
        self.named: set[str] = set()
        self.offer_card_id: str | None = None
        self.memory_text = "What we know about this customer: nothing yet."
        self.greeting_line: str | None = None
        self.caller_name: str | None = None
        self.recording = RecordingConsent.unknown
        self.outcome: str | None = None
        self.ending: str | None = None
        self.last_caller_line = ""
        # Set by the call. When set, hanging up waits for the goodbye and a short gap.
        self.on_end_call: Callable[[], None] | None = None
        self.client_tz = "Asia/Kolkata"
        self.params: CallStartParams | None = None
        self.caller_phone: str | None = None
        self.injector: Any = None
        self.llm_provider = "sarvam"
        self.llm_model = "sarvam-105b-conversations"
        self.stt_provider = "sarvam"
        self.tts_provider = "sarvam"
        self._factory = factory
        self._use_database = use_database
        self._score_warned = False
        self.emit: Callable[..., None] | None = None

    def bind_settings(self, settings: Settings) -> None:
        self.llm_provider = settings.llm_provider
        self.llm_model = settings.llm_model
        self.stt_provider = settings.stt_provider
        self.tts_provider = settings.tts_provider

    def prompt_suffix(self) -> str:
        """Notes and the current stage, appended to the system prompt."""
        name = self._card_name()
        task = task_message(self.state, card_name=name)
        told = _told_line(self.told)
        notes = f"{self.memory_text}\n{told}" if told else self.memory_text
        if self.done:
            notes += (
                f"\nAlready done on this call: {', '.join(self.done)}. Do not ask for these again."
            )
        return f"{MARKER}{notes}\n\nCurrent stage:\n{task}"

    def refresh_prompt(self, context: LLMContext) -> None:
        messages = list(context.messages)
        if not messages or not isinstance(messages[0], dict):
            return
        # Rebuilt from the live prompt, so a saved edit reaches a call in progress.
        base = system_prompt(self.catalog)
        updated = dict(messages[0])
        updated["content"] = base + self.prompt_suffix()
        messages[0] = cast(LLMContextMessage, updated)
        context.set_messages(messages)
        # The question the prompt now asks her to put to the caller, if any.
        shown = next_question(self.state) if self.state.stage is StageReached.discovery else None
        self._shown_question = shown[0] if shown else None

    def tool_schemas(self) -> list[FunctionSchema]:
        """Tools for this stage, plus moving to the next stage. No decision tools."""
        specs = _contract_tools()
        schemas: list[FunctionSchema] = []
        names = sorted(allowed_tools(self.state.stage) - DECISION_TOOLS)
        for name in names:
            spec = specs.get(name)
            if spec is None:
                continue
            parameters = spec["parameters"]
            schemas.append(
                FunctionSchema(
                    name=name,
                    description=spec["description"],
                    properties=parameters.get("properties", {}),
                    required=list(parameters.get("required", [])),
                    handler=self.handle,
                )
            )
        here = self.state.stage
        targets = [stage for stage in StageReached if stage in EDGES[here]]
        if not targets:
            return schemas  # wrap_up: nowhere left to go
        guide = "\n".join(f"- {stage.value}: {STAGE_GUIDE[stage]}" for stage in targets)
        schemas.append(
            FunctionSchema(
                name="move_stage",
                description=(
                    f"The call is in the {here.value} stage. Call move_stage whenever the "
                    "caller's purpose changes, before you reply. Never say a stage name "
                    "aloud. Each stage gives you different tools, so if a tool you need is "
                    "not in your list, move to the stage that has it first. "
                    "Stages you can move to from here:\n"
                    f"{guide}\n"
                    "Pass card_id only for a card recommend_cards ranked or the caller "
                    "named. Pass said with annual_fee, interest_rate or kfs_mitc as soon "
                    "as you have spoken them."
                ),
                properties={
                    "stage": {
                        "type": "string",
                        "enum": [stage.value for stage in targets],
                        "description": "The stage to move to, from the list above.",
                    },
                    "card_id": {
                        "type": "string",
                        "description": "The one catalog card you choose to talk about.",
                    },
                    "said": {
                        "type": "array",
                        "items": {
                            "type": "string",
                            "enum": ["annual_fee", "interest_rate", "kfs_mitc"],
                        },
                        "description": "Disclosure lines you have already spoken.",
                    },
                },
                required=["stage"],
                handler=self.handle,
            )
        )
        return schemas

    async def open(self, params: CallStartParams) -> None:
        """Load notes for this phone and store the call when Postgres is up."""
        self.params = params
        if params.client_tz.strip():
            self.client_tz = params.client_tz.strip()
        factory = await self._connect()
        if factory is None:
            return
        try:
            async with factory() as session:
                await load_prompts(session)
                persona = (
                    await get_persona(session, params.persona_id) if params.persona_id else None
                )
                customer = (
                    await apply_persona(session, persona, params.visitor_id)
                    if persona is not None
                    else None
                )
                if customer is None:
                    persona = None
                    customer = await CustomerRepo(session).get_or_create_by_phone(
                        params.phone_e164,
                        params.visitor_id,
                        params.persona_id,
                    )
                ctx = await load_customer_context(session, customer.phone_e164 or params.phone_e164)
                if persona is not None:
                    ctx = persona_context(ctx, persona)
                started = datetime.now(UTC)
                call = Call.model_validate(
                    {
                        "call_id": params.call_id,
                        "customer_id": customer.id,
                        "visitor_id": params.visitor_id,
                        "started_at": started,
                        "recommended_card_ids": [],
                        "stage_reached": StageReached.greeting.value,
                        "recording_consent": RecordingConsent.unknown.value,
                        "llm_provider": self.llm_provider,
                        "llm_model": self.llm_model,
                        "stt_provider": self.stt_provider,
                        "tts_provider": self.tts_provider,
                        "eval_status": EvalStatus.pending.value,
                    }
                )
                await CallRepo(session).create(call)
                await session.commit()
            self.customer_id = customer.id
            self.caller_phone = customer.phone_e164 or params.phone_e164
            self.call_stored = True
            self._apply_context(ctx)
        except Exception:
            _warn_notes()
            self.call_stored = False

    def note_caller_line(self, text: str) -> None:
        """Keep the caller's latest words. They show whether the caller said no."""
        self.last_caller_line = text
        self.named |= named_cards(text, self.catalog)

    async def finish(self, end_reason: str) -> None:
        """Store how the call ended. A missing database does not raise."""
        if not self.call_stored or self.params is None or self._factory is None:
            return
        reason = self.ending or end_reason
        try:
            EndReason(reason)
        except ValueError:
            reason = EndReason.user_hangup.value
        outcome = self.outcome
        if outcome is not None:
            try:
                Outcome(outcome)
            except ValueError:
                outcome = None
        # The call only records a lead or a callback. "Not interested" and
        # "dropped" are decided from how it ended and the caller's last words.
        # Calling end_call is a deliberate ending, whatever reason the model named.
        deliberate = self.ending is not None
        outcome = final_outcome(
            outcome,
            EndReason.agent_end.value if deliberate else reason,
            self.last_caller_line,
        )
        self.outcome = outcome
        try:
            async with self._factory() as session:
                await CallRepo(session).finish(
                    self.params.call_id,
                    reason,
                    outcome,
                    self.furthest.value,
                )
                row = await session.get(CallRow, self.params.call_id)
                if row is not None:
                    row.recording_consent = self.recording.value
                    if self.recording is RecordingConsent.declined:
                        row.recording_path = None
                await session.commit()
        except Exception:
            _warn_notes()
            return
        await self._store_score()

    async def _store_score(self) -> None:
        """Write the score after the ending is stored. A failure leaves the call pending."""
        if self._factory is None or self.params is None:
            return
        try:
            await store_score(
                self._factory,
                call_id=self.params.call_id,
                card_id=self.state.active_card_id,
                outcome=self.outcome,
            )
        except Exception:
            if not self._score_warned:
                logger.warning("call score was not stored")
                self._score_warned = True

    def _note(self, event: str, /, **payload: Any) -> None:
        if self.emit is not None:
            self.emit(event, **payload)

    async def before_reply(self, context: LLMContext) -> None:
        """The caller has spoken. Move on from the greeting without asking the model.

        The first thing a caller says always ends the greeting, so the server makes
        that move itself. The model can still choose a service request, a card or an
        explanation from there. This saves a whole model round trip on the first turn.
        """
        if self.state.stage is not StageReached.greeting:
            self._retire_asked_question(context)
            return
        before = self.state.stage
        try:
            self.state = transition(self.state, StageReached.discovery)
        except ShapeError:
            return
        self._note_stage()
        self._note(
            "stage.changed",
            stage=self.state.stage.value,
            previous=before.value,
            card_id=self.state.active_card_id,
            by="server",
        )
        context.set_tools(ToolsSchema(standard_tools=self.tool_schemas()))
        self.refresh_prompt(context)

    def _retire_asked_question(self, context: LLMContext) -> None:
        """Ask each discovery question once. The caller has now had their turn.

        The prompt names the next blank question every turn. If the model does not
        save the answer, that question would be named again on every turn. So a
        question that was in the prompt for the last reply counts as asked, and
        the next one takes its place.
        """
        shown = self._shown_question
        if shown is None or shown in self.state.known_fields:
            return
        self.state = record_answer(self.state, shown)
        self.refresh_prompt(context)

    async def handle(self, params: FunctionCallParams) -> None:
        arguments = dict(params.arguments)
        self._note("tool.called", name=params.function_name, arguments=_journal_args(arguments))
        before = self.state.stage
        result = await self.dispatch(params.function_name, arguments)
        self._note("tool.result", **_journal_result(params.function_name, result))
        if self.state.stage is not before:
            self._note(
                "stage.changed",
                stage=self.state.stage.value,
                previous=before.value,
                card_id=self.state.active_card_id,
            )
        if result.get("ok") and params.function_name == "move_stage":
            params.context.set_tools(ToolsSchema(standard_tools=self.tool_schemas()))
            self.refresh_prompt(params.context)
        elif params.function_name == "update_customer_profile":
            self.refresh_prompt(params.context)
        elif result.get("ok") and params.function_name in _DONE_LABELS:
            label = _DONE_LABELS[params.function_name]
            if label not in self.done:
                self.done.append(label)
            self.refresh_prompt(params.context)
        await params.result_callback(result)
        if result.get("ok") and params.function_name == "end_call":
            if self.on_end_call is not None:
                self.on_end_call()
                return
            queue = getattr(params.pipeline_worker, "queue_frames", None)
            if queue is not None:
                await queue([EndFrame()])

    async def dispatch(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        """Run one tool. Stage rules are checked here."""
        try:
            if name == "move_stage":
                return self._move(args)
            if name not in allowed_tools(self.state.stage):
                return _fail(
                    "tool_not_in_stage",
                    "That action is not available in this part of the call.",
                )
            if name == "list_cards":
                return self._list(args)
            if name == "search_faqs":
                return self._faqs(args)
            if name == "recommend_cards":
                return self._recommend(args)
            if name == "get_card_details":
                return self._details(args)
            if name == "update_customer_profile":
                return await self._update(args)
            if name == "capture_lead":
                return await self._lead(args)
            if name == "schedule_callback":
                return await self._callback(args)
            if name == "forward_request":
                return await self._forward(args)
            if name == "set_consent":
                return await self._consent(args)
            if name == "end_call":
                return self._end(args)
        except Exception:
            logger.exception("tool failed", tool=name)
            return _fail("tool_failed", "That action did not complete. Continue the conversation.")
        return _fail("unknown_tool", "That action is not available.")

    def _move(self, args: dict[str, Any]) -> dict[str, Any]:
        card_id = args.get("card_id")
        if isinstance(card_id, str) and card_id.strip():
            refused = self._unranked(card_id.strip())
            if refused is not None:
                return refused
            try:
                self.state = choose_card(self.state, card_id.strip(), self.catalog)
            except ShapeError as exc:
                return _fail(exc.code, exc.message)
            self._sync_card()
        raw_said = args.get("said")
        allowed_said = {"annual_fee", "interest_rate", "kfs_mitc"}
        pending: list[str] = []
        if isinstance(raw_said, list):
            pending = [kind for kind in raw_said if isinstance(kind, str) and kind in allowed_said]
        noted = self._note_said(pending)
        if isinstance(noted, dict):
            return noted
        raw_stage = args.get("stage")
        if not isinstance(raw_stage, str):
            return _fail("unknown_stage", "That stage is not part of the call.")
        try:
            target = StageReached(raw_stage)
        except ValueError:
            return _fail("unknown_stage", "That stage is not part of the call.")
        try:
            self.state = transition(self.state, target)
        except ShapeError as exc:
            return _fail(exc.code, exc.message)
        self._note_stage()
        leftover = self._note_said(pending)
        if isinstance(leftover, dict) and leftover["error"]["code"] != "disclosure_stage":
            return leftover
        return {"ok": True, "data": {"stage": self.state.stage.value}}

    def _note_said(self, kinds: list[str]) -> dict[str, Any] | None:
        for kind in kinds:
            if (self.state.active_card_id, kind) in self.state.disclosures:
                continue
            try:
                self.state = note_disclosure(self.state, kind)
            except ShapeError as exc:
                if exc.code == "disclosure_stage":
                    return None
                return _fail(exc.code, exc.message)
        return None

    def _list(self, args: dict[str, Any]) -> dict[str, Any]:
        kwargs: dict[str, Any] = {}
        if args.get("query") is not None:
            kwargs["query"] = args["query"]
        if "limit" in args:
            kwargs["limit"] = args["limit"]
        return list_cards(self.catalog, **kwargs)

    def _faqs(self, args: dict[str, Any]) -> dict[str, Any]:
        if "limit" in args:
            return search_faqs(args.get("query"), args["limit"])
        return search_faqs(args.get("query"))

    def _recommend(self, args: dict[str, Any]) -> dict[str, Any]:
        kwargs: dict[str, Any] = {}
        if args.get("income_band_annual") is not None:
            kwargs["income_band"] = args["income_band_annual"]
        if "limit" in args:
            kwargs["limit"] = args["limit"]
        result = match_cards(self.catalog, args.get("needs"), **kwargs)
        if result.get("ok"):
            self.ranked.update(card["card_id"] for card in result["data"]["cards"])
        return result

    def _unranked(self, card_id: str) -> dict[str, Any] | None:
        """Refuse a card nothing on this call points to. None means it may be chosen."""
        if self.state.stage in {StageReached.service, StageReached.wrap_up}:
            return None  # choose_card refuses these with its own reason
        allowed = self.ranked | self.named | {self.state.active_card_id, self.offer_card_id}
        if card_id in allowed or card_id not in self.catalog.ids():
            return None  # an unknown id gets the unknown_card reason from choose_card
        return _fail(
            "card_not_ranked",
            "Do not pick a card on your own. Call recommend_cards with what the caller "
            "wants and pick from the cards it returns, unless the caller named this card.",
        )

    def _details(self, args: dict[str, Any]) -> dict[str, Any]:
        card_id = args.get("card_id")
        if not isinstance(card_id, str):
            return _fail("unknown_card", "Name the card to look up.")
        fields = args.get("fields")
        if fields is not None and not isinstance(fields, list):
            return _fail("invalid_fields", "fields must be a list of names.")
        return get_card_details(self.catalog, card_id, fields)

    async def _update(self, args: dict[str, Any]) -> dict[str, Any]:
        fields = args.get("fields")
        if not isinstance(fields, dict) or not fields:
            return _fail("empty_profile", "Send at least one profile field to save.")
        if contains_secret(fields):
            return _fail(
                "pii_refused",
                "Do not store a PAN, Aadhaar number, card number, CVV, or OTP.",
            )
        self._remember(fields)
        # Shown to the model from the next prompt on, even if the database write fails.
        self.told.update({k: v for k, v in fields.items() if v not in (None, "", [])})
        if not self.call_stored or self.customer_id is None or self.params is None:
            return _fail(
                "memory_unavailable",
                "The profile was not stored. Continue the conversation.",
            )
        factory = self._factory
        if factory is None:
            return _fail(
                "memory_unavailable",
                "The profile was not stored. Continue the conversation.",
            )
        async with factory() as session:
            result = await update_customer_profile(
                session,
                customer_id=self.customer_id,
                call_id=self.params.call_id,
                fields=fields,
            )
            if result.get("ok"):
                await session.commit()
            else:
                await session.rollback()
            return result

    async def _lead(self, args: dict[str, Any]) -> dict[str, Any]:
        if (
            not self.call_stored
            or self.customer_id is None
            or self.params is None
            or self._factory is None
        ):
            return _fail(
                "memory_unavailable",
                "The lead was not stored. Continue the conversation.",
            )
        card_id = args.get("card_id")
        if not isinstance(card_id, str):
            return _fail("unknown_card", "Name the card for the lead.")
        said = {kind for saved, kind in self.state.disclosures if saved == card_id}
        async with self._factory() as session:
            result = await capture_lead(
                session,
                customer_id=self.customer_id,
                call_id=self.params.call_id,
                card_id=card_id,
                full_name=str(args.get("full_name", "")),
                phone=str(args.get("phone") or self.caller_phone or ""),
                disclosures_given=said,
                email=args.get("email") if isinstance(args.get("email"), str) else None,
                city=args.get("city") if isinstance(args.get("city"), str) else None,
                catalog=self.catalog,
            )
            if result.get("ok"):
                await self._file(
                    session,
                    "apply",
                    f"Agreed to apply for {card_id}.",
                    card_id=card_id,
                    email=args.get("email") if isinstance(args.get("email"), str) else None,
                )
                await session.commit()
                self.outcome = Outcome.lead_captured.value
            else:
                await session.rollback()
            return result

    async def _callback(self, args: dict[str, Any]) -> dict[str, Any]:
        if (
            not self.call_stored
            or self.customer_id is None
            or self.params is None
            or self._factory is None
        ):
            return _fail(
                "memory_unavailable",
                "The callback was not stored. Continue the conversation.",
            )
        zone = args.get("timezone")
        if not isinstance(zone, str) or not zone.strip():
            zone = self.client_tz
        async with self._factory() as session:
            result = await schedule_callback(
                session,
                customer_id=self.customer_id,
                call_id=self.params.call_id,
                phone=str(args.get("phone") or self.caller_phone or ""),
                preferred_time_text=str(args.get("preferred_time_text", "")),
                timezone=zone,
            )
            if result.get("ok"):
                await self._file(
                    session,
                    "callback",
                    "Asked for a callback.",
                    preferred_time=str(args.get("preferred_time_text", "")),
                )
                await session.commit()
                if self.outcome is None:
                    self.outcome = Outcome.callback_scheduled.value
            else:
                await session.rollback()
            return result

    async def _file(
        self,
        session: AsyncSession,
        kind: str,
        summary: str,
        *,
        card_id: str | None = None,
        email: str | None = None,
        preferred_time: str | None = None,
    ) -> None:
        """Put a saved lead or callback in the handoff queue too."""
        if self.customer_id is None or self.params is None:
            return
        customer = await CustomerRepo(session).get(self.customer_id)
        stored = await record_handoff(
            session,
            customer_id=self.customer_id,
            call_id=self.params.call_id,
            kind=kind,
            summary=summary,
            card_id=card_id,
            phone=self.caller_phone,
            email=email,
            preferred_time_text=preferred_time,
            profile=customer.profile if customer is not None else None,
        )
        data = stored.get("data")
        if isinstance(data, dict):
            self._note(
                "handoff.created",
                kind=kind,
                queue=data.get("queue"),
                card_id=card_id,
                handoff_id=data.get("handoff_id"),
            )

    async def _forward(self, args: dict[str, Any]) -> dict[str, Any]:
        if (
            not self.call_stored
            or self.customer_id is None
            or self.params is None
            or self._factory is None
        ):
            return _fail(
                "memory_unavailable",
                "The request was not forwarded. Say a specialist will follow up and continue.",
            )
        async with self._factory() as session:
            result = await forward_request(
                session,
                customer_id=self.customer_id,
                call_id=self.params.call_id,
                phone=self.caller_phone,
                arguments=args,
                catalog=self.catalog,
            )
            if not result.get("ok"):
                await session.rollback()
                return result
            await session.commit()
        data = result["data"]
        if self.outcome is None:
            self.outcome = Outcome.info_only.value
        if not data.get("duplicate"):
            self._note(
                "handoff.created",
                kind=data["kind"],
                queue=data["queue"],
                card_id=data.get("card_id"),
                handoff_id=data["handoff_id"],
            )
        return result

    async def _consent(self, args: dict[str, Any]) -> dict[str, Any]:
        recording = args.get("recording") if isinstance(args.get("recording"), bool) else None
        marketing = args.get("marketing") if isinstance(args.get("marketing"), bool) else None
        if recording is True:
            self.recording = RecordingConsent.granted
        elif recording is False:
            self.recording = RecordingConsent.declined
        if (
            not self.call_stored
            or self.customer_id is None
            or self.params is None
            or self._factory is None
        ):
            if recording is None and marketing is None:
                return _fail("empty_consent", "Send recording or marketing consent.")
            return {
                "ok": True,
                "data": {
                    "recording": recording,
                    "marketing": marketing,
                    "delete_buffered_audio": recording is False,
                    "stored": False,
                },
            }
        async with self._factory() as session:
            result = await set_consent(
                session,
                customer_id=self.customer_id,
                call_id=self.params.call_id,
                recording=recording,
                marketing=marketing,
            )
            if result.get("ok"):
                await session.commit()
            else:
                await session.rollback()
            return result

    def _end(self, args: dict[str, Any]) -> dict[str, Any]:
        reason = args.get("reason")
        if not isinstance(reason, str):
            return _fail("invalid_reason", "reason must be a known end reason.")
        try:
            EndReason(reason)
        except ValueError:
            return _fail("invalid_reason", "reason must be a known end reason.")
        self.ending = reason
        return {"ok": True, "data": {"end_reason": reason}}

    def _remember(self, fields: dict[str, Any]) -> None:
        state = self.state
        for name, value in fields.items():
            if name not in _QUESTION_FIELDS or value in (None, "", []):
                continue
            if name in state.known_fields:
                continue
            state = record_answer(state, name)
        self.state = state

    def _apply_context(self, ctx: CustomerContext) -> None:
        self.memory_text = to_prompt(ctx)
        profile = ctx.profile
        self.caller_name = (profile.display_name if profile is not None else None) or (
            ctx.customer.display_name if ctx.customer is not None else None
        )
        known: frozenset[str] = frozenset()
        case_line: str | None = None
        offer = False
        if profile is not None:
            known = _known_fields(profile)
            if profile.open_case is not None:
                case_line = profile.open_case.summary
            offer = profile.offer is not None
            self.offer_card_id = profile.offer.card_id if profile.offer is not None else None
        summary = None
        if ctx.last_summaries:
            last = max(ctx.last_summaries, key=lambda item: item.started_at)
            summary = last.summary
        self.state = initial_state(known_fields=known, prior_summary=summary)
        self.greeting_line = greeting_extra(
            open_case=case_line,
            offer=offer,
            last_summary=summary,
        )

    def _note_stage(self) -> None:
        if _STAGE_ORDER.index(self.state.stage) > _STAGE_ORDER.index(self.furthest):
            self.furthest = self.state.stage

    def _sync_card(self) -> None:
        if self.injector is not None:
            self.injector.set_card(self.state.active_card_id)

    def _card_name(self) -> str | None:
        if self.state.active_card_id is None:
            return None
        try:
            return self.catalog.get(self.state.active_card_id).name
        except KeyError:
            return self.state.active_card_id

    async def _connect(self) -> Factory | None:
        if self._factory is not None:
            return self._factory
        if not self._use_database:
            return None
        engine = await _shared_engine()
        if engine is None:
            return None
        self._factory = session_factory(engine)
        return self._factory


class LiveMemory:
    """Loads notes before the greeting and stores the ending after the call."""

    def __init__(self, live: LiveCall) -> None:
        self.live = live

    def bind_settings(self, settings: Settings) -> None:
        self.live.bind_settings(settings)

    async def load_customer(self, params: CallStartParams) -> None:
        await self.live.open(params)

    async def finalise_call(self, call: Call) -> None:
        reason = self.live.ending
        if reason is None and call.end_reason is not None:
            reason = call.end_reason.value
        await self.live.finish(reason or EndReason.user_hangup.value)

    def note_caller_line(self, text: str) -> None:
        self.live.note_caller_line(text)

    def prompt_suffix(self) -> str:
        return self.live.prompt_suffix()

    @property
    def greeting_line(self) -> str | None:
        return self.live.greeting_line

    @property
    def caller_name(self) -> str | None:
        return self.live.caller_name


class LiveTools:
    def __init__(self, live: LiveCall) -> None:
        self.live = live

    @property
    def on_end_call(self) -> Callable[[], None] | None:
        return self.live.on_end_call

    @on_end_call.setter
    def on_end_call(self, callback: Callable[[], None] | None) -> None:
        self.live.on_end_call = callback

    def schemas(self) -> list[FunctionSchema]:
        return self.live.tool_schemas()


class LiveFlow:
    """The stage list lives on the call. This does not start a second flow."""

    def __init__(self, live: LiveCall) -> None:
        self.live = live

    def build(self, params: CallStartParams) -> None:
        return None


class _LiveGuards:
    """The sentence check sits in front of the voice. Nothing checks the caller."""

    def __init__(self, output: SentenceGuard) -> None:
        self.input_processor = None
        self.output_processor = output


class CallSearch:
    """This call's search injector. The index itself is shared."""

    def __init__(self, injector: Any) -> None:
        self.processor = injector
        self.injector = injector


def live_deps(
    catalog: Catalog | None = None,
    *,
    index_dir: Path | None = None,
    use_database: bool = True,
    factory: Factory | None = None,
) -> BotDeps:
    """Real notes, search, tools, stages, timing, and the sentence check."""
    cards = catalog or load_catalog()
    live = LiveCall(cards, factory=factory, use_database=use_database)
    timing = TimingTelemetry()
    live.emit = timing.emit
    search = _search(index_dir, emit=timing.emit)
    if search is not None:
        live.injector = search.injector
    guard = SentenceGuard(card_id=lambda: live.state.active_card_id, emit=timing.emit)
    return BotDeps(
        catalog=cards,
        retriever=search if search is not None else StubRetriever(),
        guards=_LiveGuards(guard),
        flow_factory=LiveFlow(live),
        tools=LiveTools(live),
        memory=LiveMemory(live),
        telemetry=timing,
        turn_hook=TurnHook(live.before_reply),
    )


def _known_fields(profile: Any) -> frozenset[str]:
    found: list[str] = []
    for name, _prompt in QUESTIONS:
        value = getattr(profile, name, None)
        if value is None or value == "" or value == []:
            continue
        found.append(name)
    return frozenset(found)


def _journal_args(arguments: dict[str, Any]) -> dict[str, Any]:
    """Tool arguments for the call journey. Secrets and phone numbers are not kept."""
    if contains_secret(arguments):
        return {"redacted": True}
    kept: dict[str, Any] = {}
    for key, value in arguments.items():
        if "phone" in key and isinstance(value, str):
            kept[key] = "*" * max(len(value) - 4, 0) + value[-4:]
        elif key == "fields" and isinstance(value, dict):
            kept[key] = {
                name: ("(saved)" if "phone" in name or "email" in name else item)
                for name, item in value.items()
            }
        else:
            kept[key] = value
    return kept


def _journal_result(name: str, result: dict[str, Any]) -> dict[str, Any]:
    """A short result for the call journey. Card lookups keep ids, not whole cards."""
    if result.get("ok"):
        data = result.get("data")
        if name in {"list_cards", "get_card_details"}:
            return {"name": name, "ok": True, "data": {"summary": _card_summary(data)}}
        return {"name": name, "ok": True, "data": data if isinstance(data, dict) else {}}
    error = result.get("error")
    return {"name": name, "ok": False, "error": error if isinstance(error, dict) else {}}


def _card_summary(data: Any) -> str:
    if isinstance(data, dict):
        cards = data.get("cards")
        if isinstance(cards, list):
            return ", ".join(str(item.get("id", "?")) for item in cards if isinstance(item, dict))
        card = data.get("card")
        if isinstance(card, dict) and "id" in card:
            return str(card["id"])
    return ""


def _fail(code: str, message: str) -> dict[str, Any]:
    return {"ok": False, "error": {"code": code, "message_for_agent": message}}


def _contract_tools() -> dict[str, dict[str, Any]]:
    path = repo_root() / "contracts" / "tools.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    tools = raw.get("tools", [])
    found: dict[str, dict[str, Any]] = {}
    for item in tools:
        function = item.get("function", {})
        name = function.get("name")
        if isinstance(name, str):
            found[name] = function
    return found


def search_index_ready() -> bool:
    """True when a search index is on disk for calls to use."""
    return (default_index_dir() / "manifest.json").is_file()


def _warn_no_index(path: Path) -> None:
    global _INDEX_WARNED
    if _INDEX_WARNED:
        return
    _INDEX_WARNED = True
    logger.warning(
        "search index is missing: calls run without knowledge lookup. Run make index.",
        path=str(path),
    )


def _search(index_dir: Path | None, emit: Any = None) -> CallSearch | None:
    path = index_dir if index_dir is not None else default_index_dir()
    if not (path / "manifest.json").is_file():
        _warn_no_index(path)
        return None
    retriever = _cached_retriever(path)
    if retriever is None:
        return None
    from cardagent.knowledge.injector import RetrievalInjector

    return CallSearch(RetrievalInjector(retriever, emit=emit))


def _cached_retriever(path: Path) -> Any:
    global _INDEX_WARNED
    key = str(path)
    cached = _RETRIEVERS.get(key)
    if cached is not None:
        return cached
    try:
        from cardagent.knowledge.retriever import Retriever

        loaded = Retriever.load(path)
    except Exception:
        if not _INDEX_WARNED:
            logger.warning("search index could not be loaded", path=str(path))
            _INDEX_WARNED = True
        return None
    _RETRIEVERS[key] = loaded
    return loaded


async def notes_factory() -> Factory | None:
    """A session factory when Postgres is up. None when the call notes are down."""
    engine = await _shared_engine()
    if engine is None:
        return None
    return session_factory(engine)


async def _shared_engine() -> AsyncEngine | None:
    global _ENGINE
    if _ENGINE is not None:
        return _ENGINE
    engine = create_async_engine(
        database_url(),
        pool_pre_ping=True,
        connect_args={"timeout": 2},
    )
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception:
        await engine.dispose()
        _warn_notes()
        return None
    _ENGINE = engine
    return engine


def _warn_notes() -> None:
    global _NOTES_WARNED
    if _NOTES_WARNED:
        return
    _NOTES_WARNED = True
    logger.warning("customer notes are not connected. The call will continue.")

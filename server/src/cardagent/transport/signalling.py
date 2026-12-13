"""SmallWebRTC signalling: ICE, offer/answer, trickle, and admission.

A new peer schedules ``run_bot`` as a background task. Disconnect cancels that
task and frees the concurrency slot. Raw IP addresses are hashed before they
leave the request handler and are not stored.
"""

from __future__ import annotations

import asyncio
import contextlib
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, Protocol

import structlog
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from cardagent.config import CallSettings, Settings
from cardagent.memory.phone import indian_mobile_e164
from cardagent.transport.admission import AdmissionController
from cardagent.transport.ice import ice_servers, install_loopback_host_candidates, rtc_ice_servers
from cardagent.transport.ids import hash_ip, is_uuid7, uuid7

logger = structlog.get_logger("cardagent.transport")

# A call that never reaches connected still holds a concurrency slot. ICE can
# sit in checking without entering the state Pipecat times out, so the slot
# used to last until the process restarted. Drop it on this deadline instead.
UNHEARD_CALL_SECS = 25.0

RunBot = Callable[..., Awaitable[None]]
SettingsFactory = Callable[[], Settings]
DepsFactory = Callable[[], Any]


class OfferClient(BaseModel):
    """Browser metadata sent with the SDP offer."""

    model_config = ConfigDict(extra="ignore")

    ua: str = ""
    tz: str


class OfferBody(BaseModel):
    """``POST /api/offer`` body."""

    model_config = ConfigDict(extra="ignore")

    sdp: str
    type: str
    pc_id: str | None = None
    visitor_id: str
    phone_e164: str
    persona_id: str | None = None
    client: OfferClient


class IceCandidateBody(BaseModel):
    """One trickle candidate. Browsers send camelCase; the plan uses snake_case."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    candidate: str = ""
    sdp_mid: str = Field(default="", alias="sdpMid")
    sdp_mline_index: int = Field(default=0, alias="sdpMLineIndex")


class PatchBody(BaseModel):
    """``PATCH /api/offer`` trickle ICE body."""

    model_config = ConfigDict(extra="ignore")

    pc_id: str
    candidates: list[IceCandidateBody]


@dataclass(frozen=True, slots=True)
class CallStartParams:
    """Arguments for one new call. ``remote_ip_hash`` is not a raw address."""

    call_id: str
    visitor_id: str
    phone_e164: str
    persona_id: str | None
    client_tz: str
    remote_ip_hash: str


class ConnectionHandler(Protocol):
    """The slice of ``SmallWebRTCRequestHandler`` the session uses."""

    async def handle_web_request(
        self,
        request: Any,
        webrtc_connection_callback: Callable[[Any], Awaitable[None]],
    ) -> dict[str, str] | None: ...

    async def handle_patch_request(self, request: Any) -> None: ...


def sdp_problem(sdp: str, sdp_type: str) -> str | None:
    """Return a reason the offer cannot be answered, or None."""
    if sdp_type != "offer":
        return "type must be offer"
    text = sdp.strip()
    if not text.startswith("v=0") or "m=audio" not in text:
        return "sdp is not an audio offer"
    from aiortc.sdp import SessionDescription

    try:
        parsed = SessionDescription.parse(text)
    except Exception:
        return "sdp could not be parsed"
    if not parsed.media:
        return "sdp has no media"
    return None


def _client_host(request: Request) -> str:
    """Peer address, or the first forwarded hop when a proxy set it.

    The return value is hashed immediately by the caller and then dropped.
    """
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        first = forwarded.split(",", 1)[0].strip()
        if first:
            return first
    if request.client is None or not request.client.host:
        return "unknown"
    return request.client.host


class SessionService:
    """Admission, peer map, and the background bot task for each call."""

    def __init__(
        self,
        *,
        call_settings: CallSettings | None = None,
        admission: AdmissionController | None = None,
        handler: ConnectionHandler | None = None,
        run_bot: RunBot | None = None,
        settings_factory: SettingsFactory | None = None,
        deps_factory: DepsFactory | None = None,
    ) -> None:
        self.call_settings = call_settings or CallSettings()
        self.admission = admission or AdmissionController(
            max_concurrent=self.call_settings.max_concurrent_calls,
            rate_per_hour=self.call_settings.rate_limit_per_ip_per_hour,
        )
        logger.info(
            "open calls are not capped",
            rate_per_hour=self.call_settings.rate_limit_per_ip_per_hour,
        )
        self._handler = handler or _default_handler(self.call_settings)
        self._run_bot = run_bot or _default_run_bot
        self._settings_factory = settings_factory or Settings
        self._deps_factory = deps_factory or _default_deps
        self._calls: dict[str, _LiveCall] = {}

    def _voice_configured(self) -> bool:
        """True when speech-to-text, the language model, and speech can be built."""
        try:
            self._settings_factory()
        except Exception:
            return False
        return True

    def ice_payload(self) -> list[dict[str, Any]]:
        return ice_servers(self.call_settings)

    async def offer(self, request: Request) -> JSONResponse:
        try:
            payload = await request.json()
        except Exception:
            return JSONResponse(status_code=400, content={"error": "invalid_sdp"})
        try:
            body = OfferBody.model_validate(payload)
        except ValidationError:
            return JSONResponse(status_code=400, content={"error": "invalid_request"})
        if not is_uuid7(body.visitor_id):
            return JSONResponse(status_code=400, content={"error": "invalid_request"})
        phone = indian_mobile_e164(body.phone_e164)
        if phone is None:
            return JSONResponse(status_code=400, content={"error": "invalid_request"})
        problem = sdp_problem(body.sdp, body.type)
        if problem is not None:
            return JSONResponse(status_code=400, content={"error": "invalid_sdp"})

        if self.call_settings.transport != "smallwebrtc":
            return JSONResponse(status_code=501, content={"error": "unsupported_transport"})

        existing = self._calls.get(body.pc_id) if body.pc_id else None
        if existing is None and not self._voice_configured():
            # The offer used to succeed, then the bot died while building
            # speech-to-text. The browser stayed on Connecting and no caption
            # arrived. Refuse before admission so a missing key takes no slot.
            # The exception text stays off the response and the log.
            logger.info("offer refused", error="voice_unconfigured")
            return JSONResponse(status_code=422, content={"error": "voice_unconfigured"})
        if existing is None:
            # Hash before the address can be stored or logged.
            ip_hash = hash_ip(_client_host(request), self.call_settings.ip_hash_salt)
            decision = self.admission.try_admit(ip_hash)
            if not decision.allowed:
                logger.info(
                    "admission refused",
                    error=decision.error,
                    remote_ip_hash=ip_hash,
                )
                return JSONResponse(status_code=429, content={"error": decision.error})
            call_id = uuid7()
            params = CallStartParams(
                call_id=call_id,
                visitor_id=body.visitor_id,
                phone_e164=phone,
                persona_id=body.persona_id,
                client_tz=body.client.tz,
                remote_ip_hash=ip_hash,
            )
        else:
            call_id = existing.params.call_id
            params = existing.params

        from pipecat.transports.smallwebrtc.request_handler import SmallWebRTCRequest

        webrtc_request = SmallWebRTCRequest(
            sdp=body.sdp,
            type=body.type,
            pc_id=body.pc_id,
            request_data={
                "visitor_id": body.visitor_id,
                "phone_e164": phone,
                "persona_id": body.persona_id,
                "client": {"ua": body.client.ua, "tz": body.client.tz},
            },
        )
        started_pc: list[str] = []

        async def on_connection(connection: Any) -> None:
            if existing is not None:
                return
            started_pc.append(connection.pc_id)
            await self._start_bot(connection, params)

        took_slot = existing is None
        try:
            answer = await self._handler.handle_web_request(webrtc_request, on_connection)
        except Exception:
            await self._abort_new_call(started_pc, took_slot=took_slot)
            logger.exception("offer failed", call_id=call_id)
            return JSONResponse(status_code=400, content={"error": "invalid_sdp"})
        if not answer or "sdp" not in answer or "pc_id" not in answer:
            await self._abort_new_call(started_pc, took_slot=took_slot)
            return JSONResponse(status_code=400, content={"error": "invalid_sdp"})
        return JSONResponse(
            status_code=200,
            content={
                "sdp": answer["sdp"],
                "type": answer.get("type", "answer"),
                "pc_id": answer["pc_id"],
                "call_id": call_id,
            },
        )

    async def patch(self, request: Request) -> JSONResponse:
        try:
            payload = await request.json()
        except Exception:
            return JSONResponse(status_code=400, content={"error": "invalid_request"})
        try:
            body = PatchBody.model_validate(payload)
        except ValidationError:
            return JSONResponse(status_code=400, content={"error": "invalid_request"})
        from pipecat.transports.smallwebrtc.request_handler import (
            IceCandidate,
            SmallWebRTCPatchRequest,
        )

        patch = SmallWebRTCPatchRequest(
            pc_id=body.pc_id,
            candidates=[
                IceCandidate(
                    candidate=item.candidate,
                    sdp_mid=item.sdp_mid,
                    sdp_mline_index=item.sdp_mline_index,
                )
                for item in body.candidates
            ],
        )
        try:
            await self._handler.handle_patch_request(patch)
        except Exception:
            return JSONResponse(status_code=404, content={"error": "unknown_pc"})
        return JSONResponse(status_code=200, content={"status": "ok"})

    async def _abort_new_call(self, started_pc: list[str], *, took_slot: bool) -> None:
        """Release a slot this request took, or stop a bot that already started."""
        if started_pc:
            await self._stop(started_pc[0])
            return
        if took_slot:
            self.admission.release()

    async def _start_bot(self, connection: Any, params: CallStartParams) -> None:
        task = asyncio.create_task(self._run_guarded(connection, params), name=params.call_id)
        live = _LiveCall(params=params, task=task, connection=connection)
        self._calls[connection.pc_id] = live
        logger.info(
            "call started",
            call_id=params.call_id,
            remote_ip_hash=params.remote_ip_hash,
        )

        @connection.event_handler("connected")  # type: ignore[untyped-decorator]
        async def _on_connected(_connection: Any) -> None:
            live.heard = True

        @connection.event_handler("closed")  # type: ignore[untyped-decorator]
        async def _on_closed(_connection: Any) -> None:
            await self._stop(connection.pc_id)

        live.unheard = asyncio.create_task(
            self._drop_if_unheard(connection.pc_id),
            name=f"{params.call_id}-unheard",
        )

    async def _drop_if_unheard(self, pc_id: str) -> None:
        """Free a slot when the browser never opens the audio path."""
        try:
            await asyncio.sleep(UNHEARD_CALL_SECS)
        except asyncio.CancelledError:
            return
        live = self._calls.get(pc_id)
        if live is None or live.heard or live.stopping:
            return
        logger.info("call never connected", call_id=live.params.call_id)
        await self._stop(pc_id)

    async def _run_guarded(self, connection: Any, params: CallStartParams) -> None:
        try:
            settings = self._settings_factory()
            deps = self._deps_factory()
            await self._run_bot(connection, params, settings, deps)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("bot failed", call_id=params.call_id)
        finally:
            await self._stop(getattr(connection, "pc_id", ""))

    async def _stop(self, pc_id: str) -> None:
        live = self._calls.get(pc_id)
        if live is None or live.stopping:
            return
        live.stopping = True
        watcher = live.unheard
        if watcher is not None and watcher is not asyncio.current_task() and not watcher.done():
            watcher.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await watcher
        if not live.released:
            live.released = True
            self.admission.release()
        task = live.task
        if task is not asyncio.current_task() and not task.done():
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task
        self._calls.pop(pc_id, None)
        logger.info("call stopped", call_id=live.params.call_id)
        # A bot that dies before the pipeline used to leave the peer connection
        # up. The browser then stayed on Connecting with no captions.
        await _close_peer(live.connection)

    async def shutdown(self) -> None:
        for pc_id in list(self._calls):
            await self._stop(pc_id)


async def _close_peer(connection: Any) -> None:
    """Drop the peer so the browser's ICE check does not sit open."""
    closer = getattr(connection, "disconnect", None)
    if not callable(closer):
        closer = getattr(connection, "close", None)
    if not callable(closer):
        return
    with contextlib.suppress(Exception):
        await closer()


@dataclass
class _LiveCall:
    params: CallStartParams
    task: asyncio.Task[None]
    connection: Any
    released: bool = False
    stopping: bool = False
    heard: bool = False
    unheard: asyncio.Task[None] | None = None


def _default_handler(settings: CallSettings) -> ConnectionHandler:
    from pipecat.transports.smallwebrtc.request_handler import (
        ConnectionMode,
        SmallWebRTCRequestHandler,
    )

    install_loopback_host_candidates()
    return SmallWebRTCRequestHandler(
        ice_servers=rtc_ice_servers(settings) or None,
        connection_mode=ConnectionMode.MULTIPLE,
    )


def _default_run_bot(
    connection: Any,
    params: CallStartParams,
    settings: Settings,
    deps: Any,
) -> Awaitable[None]:
    from cardagent.pipeline.bot import run_bot

    return run_bot(connection, params, settings, deps)


def _default_deps() -> Any:
    from cardagent.pipeline.live import live_deps

    return live_deps()


def build_router(service: SessionService) -> APIRouter:
    """``/api/ice-servers``, ``/api/offer``, and trickle ``PATCH /api/offer``."""
    router = APIRouter()

    @router.get("/api/ice-servers")
    async def get_ice_servers() -> dict[str, Any]:
        return {"ice_servers": service.ice_payload()}

    @router.post("/api/offer")
    async def post_offer(request: Request) -> JSONResponse:
        return await service.offer(request)

    @router.patch("/api/offer")
    async def patch_offer(request: Request) -> JSONResponse:
        return await service.patch(request)

    return router

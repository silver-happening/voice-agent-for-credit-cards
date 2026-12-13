"""Session API with a mocked WebRTC connection. No Sarvam calls."""

from __future__ import annotations

import asyncio
from typing import Any

import httpx
from aiortc import RTCPeerConnection

from cardagent.app import create_app
from cardagent.config import CallSettings, Settings
from cardagent.transport import signalling
from cardagent.transport.admission import AdmissionController
from cardagent.transport.ids import uuid7
from cardagent.transport.signalling import SessionService

_SDP: str | None = None


async def audio_offer_sdp() -> str:
    global _SDP
    if _SDP is not None:
        return _SDP
    pc = RTCPeerConnection()
    pc.addTransceiver("audio", direction="sendrecv")
    offer = await pc.createOffer()
    await pc.setLocalDescription(offer)
    description = pc.localDescription
    assert description is not None
    _SDP = description.sdp
    await pc.close()
    return _SDP


class FakeConnection:
    def __init__(self) -> None:
        self.pc_id = f"pc-{uuid7()}"
        self.handlers: dict[str, list[Any]] = {}
        self.closes = 0

    def event_handler(self, name: str):
        def decorate(fn: Any) -> Any:
            self.handlers.setdefault(name, []).append(fn)
            return fn

        return decorate

    async def close(self) -> None:
        self.closes += 1
        if self.closes > 1:
            return
        for fn in list(self.handlers.get("closed", [])):
            await fn(self)


class FakeHandler:
    def __init__(self) -> None:
        self.connections: dict[str, FakeConnection] = {}
        self.patches: list[Any] = []

    async def handle_web_request(self, request: Any, callback: Any) -> dict[str, str]:
        if request.pc_id and request.pc_id in self.connections:
            conn = self.connections[request.pc_id]
            return {"sdp": "v=0\r\n", "type": "answer", "pc_id": conn.pc_id}
        conn = FakeConnection()
        self.connections[conn.pc_id] = conn
        await callback(conn)
        return {"sdp": "v=0\r\n", "type": "answer", "pc_id": conn.pc_id}

    async def handle_patch_request(self, request: Any) -> None:
        if request.pc_id not in self.connections:
            raise RuntimeError("missing peer")
        self.patches.append(request)


def _settings() -> Settings:
    return Settings(sarvam_api_key="test-sarvam-key")


def _service(
    *,
    max_concurrent: int = 20,
    rate: int = 10,
) -> tuple[SessionService, FakeHandler, list[Any], list[str]]:
    handler = FakeHandler()
    started: list[Any] = []
    cancelled: list[str] = []

    async def run_bot(connection: Any, params: Any, settings: Settings, deps: Any) -> None:
        started.append(params)
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            cancelled.append(params.call_id)
            raise

    service = SessionService(
        call_settings=CallSettings(),
        admission=AdmissionController(max_concurrent=max_concurrent, rate_per_hour=rate),
        handler=handler,
        run_bot=run_bot,
        settings_factory=_settings,
        deps_factory=lambda: None,
    )
    return service, handler, started, cancelled


def _body(sdp: str, visitor: str, pc_id: str | None = None) -> dict[str, Any]:
    body: dict[str, Any] = {
        "sdp": sdp,
        "type": "offer",
        "visitor_id": visitor,
        "phone_e164": "+919876543210",
        "client": {"ua": "pytest", "tz": "Asia/Kolkata"},
    }
    if pc_id:
        body["pc_id"] = pc_id
    return body


async def _client(service: SessionService) -> httpx.AsyncClient:
    app = create_app(session=service)
    transport = httpx.ASGITransport(app=app)
    return httpx.AsyncClient(transport=transport, base_url="http://test")


async def test_offer_returns_answer_and_schedules_the_bot() -> None:
    service, handler, started, _cancelled = _service()
    sdp = await audio_offer_sdp()
    visitor = uuid7()
    async with await _client(service) as client:
        response = await client.post("/api/offer", json=_body(sdp, visitor))
    assert response.status_code == 200
    await asyncio.sleep(0)
    body = response.json()
    assert body["type"] == "answer"
    assert body["pc_id"] in handler.connections
    assert body["call_id"]
    assert started[0].visitor_id == visitor
    assert started[0].phone_e164 == "+919876543210"
    assert started[0].client_tz == "Asia/Kolkata"
    assert started[0].remote_ip_hash != "127.0.0.1"
    assert "127.0.0.1" not in response.text
    assert len(started[0].remote_ip_hash) == 64
    await service.shutdown()


async def test_missing_phone_does_not_start_a_bot() -> None:
    service, _handler, started, _cancelled = _service()
    sdp = await audio_offer_sdp()
    body = _body(sdp, uuid7())
    body["phone_e164"] = "12345"
    async with await _client(service) as client:
        response = await client.post("/api/offer", json=body)
    assert response.status_code == 400
    assert response.json()["error"] == "invalid_request"
    assert started == []
    await service.shutdown()


async def test_bad_sdp_is_400_and_does_not_start_a_bot() -> None:
    service, _handler, started, _cancelled = _service()
    async with await _client(service) as client:
        response = await client.post(
            "/api/offer",
            json=_body("this is not sdp", uuid7()),
        )
    assert response.status_code == 400
    assert response.json()["error"] == "invalid_sdp"
    assert started == []
    assert service.admission.in_use == 0


async def test_default_settings_allow_more_than_twenty_open_calls(
    monkeypatch: Any,
) -> None:
    monkeypatch.delenv("MAX_CONCURRENT_CALLS", raising=False)
    monkeypatch.delenv("RATE_LIMIT_PER_IP_PER_HOUR", raising=False)
    handler = FakeHandler()

    async def run_bot(connection: Any, params: Any, settings: Settings, deps: Any) -> None:
        del connection, params, settings, deps
        await asyncio.Event().wait()

    service = SessionService(
        call_settings=CallSettings(),
        handler=handler,
        run_bot=run_bot,
        settings_factory=_settings,
        deps_factory=lambda: None,
    )
    assert service.call_settings.max_concurrent_calls == 0
    sdp = await audio_offer_sdp()
    async with await _client(service) as client:
        for _ in range(21):
            response = await client.post("/api/offer", json=_body(sdp, uuid7()))
            assert response.status_code == 200
    assert service.admission.in_use == 21
    await service.shutdown()


async def test_twenty_first_call_is_capacity() -> None:
    service, handler, _started, _cancelled = _service(max_concurrent=20, rate=100)
    sdp = await audio_offer_sdp()
    async with await _client(service) as client:
        for _ in range(20):
            response = await client.post("/api/offer", json=_body(sdp, uuid7()))
            assert response.status_code == 200
        refused = await client.post("/api/offer", json=_body(sdp, uuid7()))
    assert refused.status_code == 429
    assert refused.json() == {"error": "capacity"}
    connection = next(iter(handler.connections.values()))
    await connection.close()
    async with await _client(service) as client:
        again = await client.post("/api/offer", json=_body(sdp, uuid7()))
    assert again.status_code == 200
    await service.shutdown()


async def test_rate_limit_is_429() -> None:
    service, _handler, _started, _cancelled = _service(max_concurrent=10, rate=2)
    sdp = await audio_offer_sdp()
    async with await _client(service) as client:
        assert (await client.post("/api/offer", json=_body(sdp, uuid7()))).status_code == 200
        assert (await client.post("/api/offer", json=_body(sdp, uuid7()))).status_code == 200
        refused = await client.post("/api/offer", json=_body(sdp, uuid7()))
    assert refused.status_code == 429
    assert refused.json() == {"error": "rate_limited"}
    await service.shutdown()


async def test_renegotiation_reuses_call_id_without_another_slot() -> None:
    service, _handler, started, _cancelled = _service()
    sdp = await audio_offer_sdp()
    async with await _client(service) as client:
        first = await client.post("/api/offer", json=_body(sdp, uuid7()))
        await asyncio.sleep(0)
        pc_id = first.json()["pc_id"]
        call_id = first.json()["call_id"]
        in_use = service.admission.in_use
        second = await client.post("/api/offer", json=_body(sdp, uuid7(), pc_id))
    assert second.status_code == 200
    assert second.json()["call_id"] == call_id
    assert second.json()["pc_id"] == pc_id
    assert service.admission.in_use == in_use
    assert len(started) == 1
    await service.shutdown()


async def test_trickle_patch_and_unknown_peer() -> None:
    service, handler, _started, _cancelled = _service()
    sdp = await audio_offer_sdp()
    async with await _client(service) as client:
        created = await client.post("/api/offer", json=_body(sdp, uuid7()))
        pc_id = created.json()["pc_id"]
        patched = await client.patch(
            "/api/offer",
            json={
                "pc_id": pc_id,
                "candidates": [
                    {
                        "candidate": "candidate:1 1 UDP 1 127.0.0.1 9 typ host",
                        "sdpMid": "0",
                        "sdpMLineIndex": 0,
                    }
                ],
            },
        )
        missing = await client.patch(
            "/api/offer",
            json={"pc_id": "missing", "candidates": []},
        )
    assert patched.status_code == 200
    assert handler.patches[0].pc_id == pc_id
    assert handler.patches[0].candidates[0].sdp_mid == "0"
    assert missing.status_code == 404
    await service.shutdown()


async def test_unheard_call_frees_the_slot(monkeypatch: Any) -> None:
    monkeypatch.setattr(signalling, "UNHEARD_CALL_SECS", 0.01)
    service, handler, _started, cancelled = _service()
    sdp = await audio_offer_sdp()
    async with await _client(service) as client:
        response = await client.post("/api/offer", json=_body(sdp, uuid7()))
    assert response.status_code == 200
    pc_id = response.json()["pc_id"]
    connection = handler.connections[pc_id]
    for _ in range(50):
        if service.admission.in_use == 0 and connection.closes >= 1:
            break
        await asyncio.sleep(0.01)
    assert service.admission.in_use == 0
    assert connection.closes >= 1
    assert cancelled == [response.json()["call_id"]]
    assert service._calls == {}
    await service.shutdown()


async def test_connected_call_keeps_its_slot(monkeypatch: Any) -> None:
    monkeypatch.setattr(signalling, "UNHEARD_CALL_SECS", 0.05)
    service, handler, _started, cancelled = _service()
    sdp = await audio_offer_sdp()
    async with await _client(service) as client:
        response = await client.post("/api/offer", json=_body(sdp, uuid7()))
    await asyncio.sleep(0)
    connection = handler.connections[response.json()["pc_id"]]
    for fn in list(connection.handlers.get("connected", [])):
        await fn(connection)
    await asyncio.sleep(0.08)
    assert service.admission.in_use == 1
    assert connection.closes == 0
    assert cancelled == []
    await service.shutdown()


async def test_disconnect_cancels_the_bot_task() -> None:
    service, handler, started, cancelled = _service()
    sdp = await audio_offer_sdp()
    async with await _client(service) as client:
        response = await client.post("/api/offer", json=_body(sdp, uuid7()))
    await asyncio.sleep(0)
    assert started
    connection = handler.connections[response.json()["pc_id"]]
    await asyncio.wait_for(connection.close(), timeout=2)
    assert cancelled == [response.json()["call_id"]]
    assert service.admission.in_use == 0


async def test_missing_speech_key_refuses_the_offer_without_a_bot() -> None:
    handler = FakeHandler()
    started: list[Any] = []

    async def run_bot(connection: Any, params: Any, settings: Settings, deps: Any) -> None:
        started.append(params)

    def unconfigured() -> Settings:
        raise ValueError(
            "SARVAM_API_KEY is required when STT_PROVIDER is sarvam or sarvam_realtime"
        )

    service = SessionService(
        call_settings=CallSettings(),
        admission=AdmissionController(max_concurrent=20, rate_per_hour=10),
        handler=handler,
        run_bot=run_bot,
        settings_factory=unconfigured,
        deps_factory=lambda: None,
    )
    sdp = await audio_offer_sdp()
    async with await _client(service) as client:
        response = await client.post("/api/offer", json=_body(sdp, uuid7()))
        health = await client.get("/healthz")
        ice = await client.get("/api/ice-servers")
    assert response.status_code == 422
    assert response.json() == {"error": "voice_unconfigured"}
    assert "SARVAM_API_KEY" not in response.text
    assert started == []
    assert handler.connections == {}
    assert service.admission.in_use == 0
    assert health.status_code == 200
    assert ice.status_code == 200
    await service.shutdown()


async def test_bot_failure_closes_the_peer_and_frees_the_slot() -> None:
    handler = FakeHandler()

    async def run_bot(connection: Any, params: Any, settings: Settings, deps: Any) -> None:
        raise RuntimeError("pipeline died before speech-to-text")

    service = SessionService(
        call_settings=CallSettings(),
        admission=AdmissionController(max_concurrent=20, rate_per_hour=10),
        handler=handler,
        run_bot=run_bot,
        settings_factory=_settings,
        deps_factory=lambda: None,
    )
    sdp = await audio_offer_sdp()
    async with await _client(service) as client:
        response = await client.post("/api/offer", json=_body(sdp, uuid7()))
    assert response.status_code == 200
    connection = handler.connections[response.json()["pc_id"]]
    for _ in range(20):
        if connection.closes:
            break
        await asyncio.sleep(0)
    assert connection.closes >= 1
    assert service.admission.in_use == 0
    assert service._calls == {}
    await service.shutdown()


async def test_ice_and_healthz_stay_up() -> None:
    service, _handler, _started, _cancelled = _service()
    async with await _client(service) as client:
        health = await client.get("/healthz")
        ice = await client.get("/api/ice-servers")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert ice.json()["ice_servers"][0]["urls"] == "stun:stun.l.google.com:19302"

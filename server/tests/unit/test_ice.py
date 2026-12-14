"""ICE list and short-lived TURN credentials."""

from __future__ import annotations

import asyncio

import httpx
import pytest
from aiortc import RTCPeerConnection, RTCSessionDescription

from cardagent.app import create_app
from cardagent.config import CallSettings, Settings
from cardagent.transport.ice import (
    ice_servers,
    install_loopback_host_candidates,
    mint_turn_rest_credentials,
    parse_cors_origins,
)
from cardagent.transport.ids import uuid7
from cardagent.transport.signalling import SessionService


def test_default_ice_list_includes_stun() -> None:
    servers = ice_servers(CallSettings())
    assert servers[0]["urls"] == "stun:stun.l.google.com:19302"
    assert "credential" not in servers[0]


def test_turn_rest_secret_is_not_the_password() -> None:
    secret = "coturn-shared-secret"
    username, password = mint_turn_rest_credentials(secret, now=1_700_000_000)
    assert username == str(1_700_000_000 + 3600)
    assert password != secret
    assert secret not in password

    servers = ice_servers(
        CallSettings(turn_url="turn:turn.example.com:3478", turn_credential=secret),
        now=1_700_000_000,
    )
    turn = servers[-1]
    assert turn["urls"] == "turn:turn.example.com:3478"
    assert turn["username"] == username
    assert turn["credential"] == password
    assert secret not in turn["credential"]


def test_static_turn_username_is_kept() -> None:
    servers = ice_servers(
        CallSettings(
            turn_url="turn:turn.example.com:3478",
            turn_username="static-user",
            turn_credential="static-pass",
        )
    )
    assert servers[-1]["username"] == "static-user"
    assert servers[-1]["credential"] == "static-pass"


def _host_candidates(sdp: str, host: str) -> list[str]:
    return [
        line
        for line in sdp.splitlines()
        if line.startswith("a=candidate:") and f" {host} " in line and "typ host" in line
    ]


async def test_offer_answer_includes_loopback() -> None:
    """The live handler, not only the helper, puts loopback in the answer."""
    caller = RTCPeerConnection()
    caller.addTransceiver("audio", direction="sendrecv")
    offer = await caller.createOffer()
    await caller.setLocalDescription(offer)
    description = caller.localDescription
    assert description is not None
    await caller.close()

    async def run_bot(*_args: object) -> None:
        await asyncio.Event().wait()

    service = SessionService(
        call_settings=CallSettings(ice_servers_json="[]"),
        run_bot=run_bot,
        settings_factory=lambda: Settings(sarvam_api_key="test-sarvam-key"),
        deps_factory=lambda: None,
    )
    app = create_app(session=service)
    transport = httpx.ASGITransport(app=app)
    try:
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/offer",
                json={
                    "sdp": description.sdp,
                    "type": description.type,
                    "visitor_id": uuid7(),
                    "phone_e164": "+919876543210",
                    "client": {"ua": "pytest", "tz": "Asia/Kolkata"},
                },
            )
        assert response.status_code == 200, response.text
        assert _host_candidates(response.json()["sdp"], "127.0.0.1")
    finally:
        await service.shutdown()


async def test_answer_includes_loopback_host() -> None:
    install_loopback_host_candidates()
    caller = RTCPeerConnection()
    answerer = RTCPeerConnection()
    try:
        caller.addTransceiver("audio", direction="sendrecv")
        offer = await caller.createOffer()
        await caller.setLocalDescription(offer)
        description = caller.localDescription
        assert description is not None
        await answerer.setRemoteDescription(
            RTCSessionDescription(sdp=description.sdp, type=description.type)
        )
        answer = await answerer.createAnswer()
        await answerer.setLocalDescription(answer)
        local = answerer.localDescription
        assert local is not None
        assert _host_candidates(local.sdp, "127.0.0.1")
        assert _host_candidates(local.sdp, "::1")
    finally:
        await caller.close()
        await answerer.close()


def test_cors_accepts_commas_and_json() -> None:
    assert parse_cors_origins("http://localhost:3000, http://127.0.0.1:3000") == [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    assert parse_cors_origins('["https://demo.example"]') == ["https://demo.example"]
    assert parse_cors_origins("") == [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://[::1]:3000",
    ]


async def test_loopback_host_never_waits_on_a_stun_query() -> None:
    import aioice.ice as ice

    from cardagent.transport.ice import install_loopback_host_candidates

    install_loopback_host_candidates()

    class Protocol:
        class local_candidate:
            host = "127.0.0.1"

    with pytest.raises(OSError):
        await ice.server_reflexive_candidate(Protocol(), ("stun.example.com", 19302))  # type: ignore[arg-type]
